// Offline MIDI-to-float-PCM renderer. TinySoundFont/TinyMidiLoader are MIT
// licensed and fetched at pinned revisions by setup_music_tools.py.
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <limits>
#include <vector>
#define TSF_IMPLEMENTATION
#include "tsf.h"
#define TML_IMPLEMENTATION
#include "tml.h"

int main(int argc, char** argv)
{
    if (argc < 4 || argc > 6)
    {
        std::fprintf(stderr, "usage: render-midi BANK.sf2 INPUT.mid OUTPUT.f32 [SECONDS [GAIN_DB]]\n");
        return 2;
    }
    tsf* synth = tsf_load_filename(argv[1]);
    tml_message* midi = tml_load_filename(argv[2]);
    if (!synth || !midi)
    {
        std::fprintf(stderr, "Cannot read SoundFont or MIDI\n");
        if (synth) tsf_close(synth);
        if (midi) tml_free(midi);
        return 1;
    }
    constexpr int rate = 44100;
    constexpr int block_size = 256;
    unsigned int last_time = 0;
    for (tml_message* m = midi; m; m = m->next)
        last_time = std::max(last_time, m->time);
    double seconds = argc > 4 ? std::strtod(argv[4], nullptr) : last_time / 1000.0 + 4.0;
    double gain = argc > 5 ? std::strtod(argv[5], nullptr) : -9.0;
    if (!std::isfinite(seconds) || seconds <= 0 || seconds > 3600 ||
        !std::isfinite(gain) || gain < -100 || gain > 12)
    {
        std::fprintf(stderr, "Invalid duration or gain\n");
        tsf_close(synth); tml_free(midi);
        return 2;
    }
    tsf_set_output(synth, TSF_STEREO_INTERLEAVED, rate, static_cast<float>(gain));
    tsf_set_max_voices(synth, 512);
    for (int ch = 0; ch < 16; ch++)
        tsf_channel_set_presetnumber(synth, ch, 0, ch == 9);
    FILE* output = std::fopen(argv[3], "wb");
    if (!output)
    {
        std::perror(argv[3]); tsf_close(synth); tml_free(midi);
        return 1;
    }
    tml_message* event = midi;
    long long frame = 0;
    const long long total = std::llround(seconds * rate);
    std::vector<float> samples(block_size * 2);
    float peak = 0;
    bool good = true;
    while (frame < total)
    {
        while (event && std::llround(event->time * (rate / 1000.0)) <= frame)
        {
            const int ch = event->channel;
            switch (event->type)
            {
                case TML_PROGRAM_CHANGE:
                    tsf_channel_set_presetnumber(synth, ch, event->program, ch == 9); break;
                case TML_NOTE_ON:
                    tsf_channel_note_on(synth, ch, event->key, event->velocity / 127.0f); break;
                case TML_NOTE_OFF:
                    tsf_channel_note_off(synth, ch, event->key); break;
                case TML_PITCH_BEND:
                    tsf_channel_set_pitchwheel(synth, ch, event->pitch_bend); break;
                case TML_CONTROL_CHANGE:
                    tsf_channel_midi_control(synth, ch, event->control, event->control_value); break;
                default: break;
            }
            event = event->next;
        }
        long long count = std::min<long long>(block_size, total - frame);
        if (event)
            count = std::min(count, std::max(1LL, std::llround(event->time * (rate / 1000.0)) - frame));
        tsf_render_float(synth, samples.data(), static_cast<int>(count), 0);
        for (int i = 0; i < count * 2; i++)
        {
            if (!std::isfinite(samples[i])) good = false;
            peak = std::max(peak, std::abs(samples[i]));
        }
        if (std::fwrite(samples.data(), sizeof(float) * 2, count, output) != static_cast<size_t>(count))
        { good = false; break; }
        frame += count;
    }
    if (std::fclose(output) != 0) good = false;
    tsf_close(synth);
    tml_free(midi);
    std::fprintf(stderr, "Rendered %lld frames, %.3f seconds, raw peak %.5f\n", frame, seconds, peak);
    return good && peak > 0.00001f ? 0 : 1;
}
