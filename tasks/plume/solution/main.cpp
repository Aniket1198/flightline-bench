#include <algorithm>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <vector>

struct Face {
    int left, right;
    bool horizontal;
    double diffusion;
};

struct Wind {
    double u, v, duration;
    int source;
    double rate;
};

// The geometry is fixed even as the velocity reverses. Cache each open face once.
class Mesh {
    std::vector<Face> faces;
    std::vector<double> values, next;
    double max_diffusivity;

public:
    Mesh(int width, int height, const std::vector<double>& k, std::vector<double> initial)
        : values(std::move(initial)), next(values.size()),
          max_diffusivity(*std::max_element(k.begin(), k.end())) {
        auto connect = [&](int i, int j, bool horizontal) {
            if (!k[i] || !k[j]) return;
            const double d = 2 * k[i] * k[j] / (k[i] + k[j]);
            faces.push_back({i, j, horizontal, d});
        };
        for (int y = 0; y < height; y++) {
            for (int x = 0; x < width; x++) {
                int i = y * width + x;
                connect(i, y * width + (x + 1) % width, true);
                if (y + 1 < height) connect(i, i + width, false);
            }
        }
    }

    double advance(const Wind& w) {
        double bound = std::abs(w.u) + std::abs(w.v) + 4 * max_diffusivity;
        int steps = std::max(1, int(std::ceil(w.duration * bound / 0.8)));
        double dt = w.duration / steps;
        for (int step = 0; step < steps; ++step) {
            next = values;
            next[w.source] += dt * w.rate;
            for (const auto& face : faces) {
                const double a = values[face.left], b = values[face.right];
                const double speed = face.horizontal ? w.u : w.v;
                const double upwind = speed >= 0 ? a : b;
                const double moved = dt * (speed * upwind + face.diffusion * (a - b));
                next[face.left] -= moved;
                next[face.right] += moved;
            }
            values.swap(next);
        }
        return std::accumulate(values.begin(), values.end(), 0.0);
    }

    const std::vector<double>& field() const { return values; }
};

void dump(const std::vector<double>& values) {
    std::cout << '[';
    for (std::size_t i = 0; i < values.size(); ++i) {
        if (i) std::cout << ',';
        std::cout << values[i];
    }
    std::cout << ']';
}

int main() {
    int nx, ny, blocks;
    if (!(std::cin >> nx >> ny >> blocks)) return 1;
    std::vector<double> k(nx * ny), state(k.size());
    for (auto& d : k) std::cin >> d;
    for (auto& c : state) std::cin >> c;
    Mesh mesh(nx, ny, k, std::move(state));
    std::vector<double> mass;
    for (int i = 0; i < blocks; ++i) {
        Wind w{};
        if (!(std::cin >> w.u >> w.v >> w.duration >> w.source >> w.rate)) return 1;
        mass.push_back(mesh.advance(w));
    }
    std::cout << std::setprecision(17) << R"({"mass":)";
    dump(mass);
    std::cout << R"(,"field":)";
    dump(mesh.field());
    std::cout << "}\n";
}
