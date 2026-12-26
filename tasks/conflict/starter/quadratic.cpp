#include <algorithm>
#include <array>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <optional>
#include <vector>

using Real = long double;
using Vec = std::array<Real, 3>;

struct Track {
    Vec p, v;
};

struct Window {
    Real enter, exit;
    bool clip(Real start, Real stop) {
        enter = std::max(enter, start);
        exit = std::min(exit, stop);
        return enter <= exit;
    }
};

struct Event {
    int i, j;
    Window time;
};

struct Limits {
    Real horizon, radius, height;
};

std::optional<Window> interval(const Track& left, const Track& right, Limits lim) {
    Vec d{}, v{};
    for (int i = 0; i < 3; ++i) {
        d[i] = right.p[i] - left.p[i];
        v[i] = right.v[i] - left.v[i];
    }
    Window result{0, lim.horizon};
    if (v[2] == 0) {
        if (std::abs(d[2]) > lim.height) return {};
    } else {
        Real a = (-lim.height - d[2]) / v[2];
        Real b = (lim.height - d[2]) / v[2];
        if (!result.clip(std::min(a, b), std::max(a, b))) return {};
    }

    // The squared 2-D cross product avoids subtracting two large quadratic terms.
    const Real speed2 = v[0]*v[0] + v[1]*v[1];
    if (speed2 == 0) {
        if (d[0]*d[0] + d[1]*d[1] > lim.radius*lim.radius) return {};
    } else {
        Real cross = d[0]*v[1] - d[1]*v[0];
        Real disc = lim.radius * lim.radius * speed2 - cross * cross;
        if (disc < 0) return {};
        Real proj = -(d[0]*v[0] + d[1]*v[1]);
        Real root = std::sqrt(disc);
        if (!result.clip((proj - root)/speed2, (proj + root)/speed2)) return {};
    }
    return result;
}

std::vector<Event> find_events(const std::vector<Track>& tracks, Limits limits) {
    std::vector<Event> answer;
    auto visit = [&](int i, int j) {
        if (i > j) std::swap(i, j);
        auto w = interval(tracks[i], tracks[j], limits);
        if (w) answer.push_back({i, j, *w});
    };
    for (int i = 0; i < int(tracks.size()); ++i)
        for (int j = i + 1; j < int(tracks.size()); ++j) visit(i, j);
    std::sort(answer.begin(), answer.end(), [](const Event& x, const Event& y) {
        return x.i < y.i || (x.i == y.i && x.j < y.j);
    });
    return answer;
}

int main() {
    int count;
    Limits limits{};
    if (!(std::cin >> count >> limits.horizon >> limits.radius >> limits.height)) return 1;
    std::vector<Track> tracks(count);
    for (auto& track : tracks) {
        for (auto& x : track.p) std::cin >> x;
        for (auto& x : track.v) std::cin >> x;
    }
    auto events = find_events(tracks, limits);
    std::cout << std::setprecision(17) << '[';
    for (std::size_t k = 0; k < events.size(); ++k) {
        const auto& e = events[k];
        if (k) std::cout << ',';
        std::cout << '[' << e.i << ',' << e.j << ',' << e.time.enter << ',' << e.time.exit << ']';
    }
    std::cout << "]\n";
}
