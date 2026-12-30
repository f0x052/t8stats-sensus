#pragma once

// Speed in 0.001 km/h, fuel in mL/h, HV power in watts (+ discharge).
struct Sample {
  unsigned tick;
  int speed, fuel, watts;
};

// App-defined IPC. With pack readings, sign must explicitly identify discharge.
struct Reading {
  unsigned tick;
  int speed, fuel, watts;
  int millivolts, milliamps, dischargeSign;
};

struct Feed {
  unsigned sequence;
  Reading reading;
};
static_assert(sizeof(Feed) == 32, "Unexpected telemetry layout");

using Publish = void (*)(const char *, int);

extern "C" {
void sample(unsigned now, const Sample *reading);
void ingest(unsigned now, const Reading *reading);
void publish(Publish send);
void browse();
bool archive();
unsigned snapshot_size();
const void *snapshot();
bool restore(const void *bytes, unsigned size);
}
