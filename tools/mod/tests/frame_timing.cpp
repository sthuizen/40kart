// SPDX-License-Identifier: GPL-3.0-or-later
#include "utils/frame_timing.hpp"
#include <cassert>

int main()
{
    using namespace std::chrono;
    steady_clock::time_point now{};
    FrameTiming t(true), off(false);
    for (auto* meter : {&t, &off})
    {
        meter->sample(now, true);
        for (int i = 0; i < 100; ++i)
        {
            now += microseconds(i < 95 ? 20001 : i < 99 ? 33301 : 50000);
            meter->sample(now, true);
        }
    }
    assert(off.count() == 0);
    assert(t.count() == 100 && t.slow() == 0);
    assert(t.percentile(95) == 20.1 && t.percentile(99) == 33.4);
    t.sample(now, false);
    now += seconds(3);
    t.sample(now, true);
    assert(t.count() == 100 && t.fps() > 47 && t.fps() < 49);
    t.sample(now + seconds(1), true);
    assert(t.percentile(100) == 1000 && t.slow() == 1);
    t.sample(now + seconds(3), true);
    assert(t.percentile(100) == -1 && t.slow() == 2);
}
