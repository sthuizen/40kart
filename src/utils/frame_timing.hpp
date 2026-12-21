// SPDX-License-Identifier: GPL-3.0-or-later
#ifndef HEADER_FRAME_TIMING_HPP
#define HEADER_FRAME_TIMING_HPP

#include <chrono>
#include <cstdint>
#include <vector>

// Intervals between consecutive active main-loop starts, not GPU timestamps.
class FrameTiming
{
    using Clock = std::chrono::steady_clock;
    Clock::time_point m_last{};
    bool m_active = false;
    // Round up to tenths of a millisecond. The last bucket is overflow.
    std::vector<uint64_t> m_bins;
    uint64_t m_count = 0, m_slow = 0;
    double m_seconds = 0;

public:
    explicit FrameTiming(bool enabled) : m_bins(enabled ? 10002 : 0) {}

    void sample(Clock::time_point now, bool active)
    {
        if (active && m_active && now > m_last && !m_bins.empty())
        {
            const auto ns = std::chrono::duration_cast<std::chrono::nanoseconds>(
                now - m_last).count();
            const auto bucket = ns > 1000000000 ? 10001 : (ns + 99999) / 100000;
            ++m_bins[bucket];
            ++m_count;
            m_seconds += ns * 1e-9;
            if (ns > 50000000) ++m_slow;
        }
        m_last = now;
        m_active = active;
    }

    uint64_t count() const { return m_count; }
    uint64_t slow() const { return m_slow; }
    double fps() const { return m_seconds > 0 ? m_count / m_seconds : 0; }

    // Nearest rank. Return -1 rather than report a fictitious 1 s upper bound.
    double percentile(unsigned percent) const
    {
        if (!m_count || !percent || percent > 100) return -1;
        const uint64_t rank = (m_count * percent + 99) / 100;
        uint64_t seen = 0;
        for (unsigned i = 0; i + 1 < m_bins.size(); ++i)
        {
            seen += m_bins[i];
            if (seen >= rank) return i / 10.0;
        }
        return -1;
    }
};
#endif
