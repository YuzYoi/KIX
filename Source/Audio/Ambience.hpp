#pragma once
#include <memory>
@class NSDictionary;
class World;

// Main-thread controls. Construction is silent and allocates no audio device.
class Ambience {
    struct Impl;
    std::unique_ptr<Impl> p;
public:
    explicit Ambience(NSDictionary* scene);
    ~Ambience();
    // The return value is the requested state. Device connection, recovery and
    // shutdown are asynchronous. Query these flags while sound is requested.
    bool enabled(bool requested);
    bool ready() const noexcept;
    bool failed() const noexcept; // unavailable, retrying in the background
    void update(const World& world, double dt);
};

// Offline test renders to memory, without opening hardware.
void ambienceTests(NSDictionary* scene);
