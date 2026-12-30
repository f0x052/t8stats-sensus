#include "view.h"
#include "tracker.h"

namespace {
QObject *screen;
const volatile Feed *feed;
wchar_t directory[300], current[320], backup[320], pending[320];
bool storageReady, dirty;
unsigned lastSave;

void send(const char *key, int value) { screen->setProperty(key, QVariant(value)); }

// Keep optional, firmware-dependent AppSettingLib calls out of the tracker process.
const wchar_t configName[] = L"T8StatsSensusConfigV1";
struct CarConfig { int model, engine, propulsion, gearbox, level; unsigned ready; };
HANDLE configMap, configProcess;
CarConfig *configResult;
unsigned configStart;
bool configRequested;

void finish_config(int state)
{
  if (configProcess) CloseHandle(configProcess);
  if (configMap) CloseHandle(configMap);
  configProcess = configMap = 0;
  send("configState", state);
}

void request_config()
{
  if (configRequested) return;
  configRequested = true;
  wchar_t exe[260], args[] = L"--vehicle-config";
  DWORD n = GetModuleFileNameW(0, exe, 260);
  configMap = CreateFileMappingW(INVALID_HANDLE_VALUE, 0, PAGE_READWRITE, 0, sizeof(CarConfig), configName);
  if (configMap) {
    configResult = static_cast<CarConfig *>(MapViewOfFile(configMap, FILE_MAP_ALL_ACCESS, 0, 0, sizeof(CarConfig)));
    if (configResult) configResult->ready = 0;
  }
  PROCESS_INFORMATION process = {};
  if (!n || n >= 260 || !configResult || !CreateProcessW(exe, args, 0, 0, FALSE, 0, 0, 0, 0, &process)) {
    finish_config(-1);
    return;
  }
  CloseHandle(process.hThread);
  configProcess = process.hProcess;
  configStart = GetTickCount();
  send("configState", 1);
}

void poll_config(unsigned now)
{
  if (!configProcess) return;
  DWORD result = WaitForSingleObject(configProcess, 0);
  if (result == WAIT_TIMEOUT && now - configStart < 5000) return;
  if (result != WAIT_OBJECT_0 || !__atomic_load_n(&configResult->ready, __ATOMIC_ACQUIRE)) {
    if (result == WAIT_TIMEOUT && !TerminateProcess(configProcess, 1))
      ihu_log(L"[monitor] configuration helper did not stop: %u", GetLastError());
    finish_config(result == WAIT_TIMEOUT ? -2 : -1);
    return;
  }
  const CarConfig *c = configResult;
  send("modelCode", c->model);
  send("engineCode", c->engine);
  send("propulsionCode", c->propulsion);
  send("gearboxCode", c->gearbox);
  send("levelCode", c->level);
  finish_config(2);
}

bool load(const wchar_t *path)
{
  DWORD length = 0;
  void *bytes = ihu_read_file(path, &length);
  if (!bytes) return false;
  bool ok = restore(bytes, length);
  ihu_free(bytes);
  return ok;
}

bool save()
{
  if (!storageReady || !dirty) return storageReady;
  HANDLE f = CreateFileW(pending, GENERIC_WRITE, 0, 0, CREATE_ALWAYS, FILE_ATTRIBUTE_NORMAL, 0);
  if (f == INVALID_HANDLE_VALUE) return false;
  DWORD written = 0;
  bool ok = WriteFile(f, snapshot(), snapshot_size(), &written, 0) &&
            written == snapshot_size() && FlushFileBuffers(f);
  CloseHandle(f);
  if (!ok) return false;
  if (ihu_file_exists(current)) {
    if (ihu_file_exists(backup) && !DeleteFileW(backup)) return false;
    if (!MoveFileW(current, backup)) return false;
  }
  if (!MoveFileW(pending, current)) return false;
  dirty = false;
  return true;
}

class Monitor : public QObject {
public:
  Monitor() : QObject(0) {}
  const QMetaObject *metaObject() const override { return qobject_meta_import; }
  void timerEvent(QTimerEvent *) override
  {
    unsigned now = GetTickCount();
    poll_config(now);
    if (feed) {
      unsigned seq = __atomic_load_n(&feed->sequence, __ATOMIC_ACQUIRE);
      if (seq && !(seq & 1) && seq != lastSequence) {
        const volatile Reading &r = feed->reading;
        Reading reading = {r.tick, r.speed, r.fuel, r.watts, r.millivolts, r.milliamps, r.dischargeSign};
        __atomic_thread_fence(__ATOMIC_ACQUIRE);
        if (seq == __atomic_load_n(&feed->sequence, __ATOMIC_RELAXED)) {
          now = GetTickCount();
          ingest(now, &reading);
          dirty = true;
          lastSequence = seq;
          lastSeen = reading.tick;
        }
      }
    }
    if (now - lastSeen > 2500) sample(now, nullptr);
    if (now - lastStatus >= 1000) {
      send("uptimeSeconds", now / 1000);
      send("sampleAge", lastSequence ? int((now - lastSeen) / 1000) : -1);
      lastStatus = now;
    }
    if (now - lastSave >= 30000) {
      send("storageError", !save());
      lastSave = now;
    }
    publish(send);
  }
private:
  unsigned lastSequence = 0, lastSeen = 0, lastStatus = 0;
};
}

void monitor_start(QObject *root)
{
  screen = root;
  wsprintfW(directory, L"%sdata", g_base);
  wsprintfW(current, L"%s\\trips.bin", directory);
  wsprintfW(backup, L"%s\\trips.bak", directory);
  wsprintfW(pending, L"%s\\trips.tmp", directory);
  storageReady = CreateDirectoryW(directory, 0) || GetFileAttributesW(directory) != INVALID_FILE_ATTRIBUTES;
  if (storageReady && (ihu_file_exists(current) || ihu_file_exists(backup))) {
    if (!load(current)) {
      storageReady = load(backup) && (!ihu_file_exists(current) || DeleteFileW(current));
      dirty = storageReady;
      ihu_log(L"[monitor] history recovery from backup: %d", storageReady);
    }
  }
  send("storageError", !storageReady);
  // App-defined read-only IPC input, not a vehicle or diagnostic command channel.
  HANDLE map = CreateFileMappingW(INVALID_HANDLE_VALUE, 0, PAGE_READWRITE, 0,
                                  sizeof(Feed), L"SensusPowertrainV1");
  if (map) {
    feed = static_cast<const volatile Feed *>(MapViewOfFile(map, 4 /* FILE_MAP_READ */, 0, 0, sizeof(Feed)));
    CloseHandle(map);
  }
  send("feedReady", feed != nullptr);
  if (!feed) ihu_log(L"[monitor] telemetry mapping unavailable: %u", GetLastError());
  lastSave = GetTickCount();
  Monitor *monitor = new (ihu_alloc(sizeof(Monitor))) Monitor();
  if (!monitor->startTimer(250, Qt::CoarseTimer)) {
    send("feedReady", -2);
    ihu_log(L"[monitor] timer unavailable");
  }
  publish(send);
}

void monitor_diagnostics()
{
  request_config();
  // Windows CE structures and driver markers follow SPAppstore/core/platform/hardware.c.
  static HANDLE core;
  if (!core) core = LoadLibraryW(L"coredll.dll");
  if (core) {
    using Fill = void (*)(void *);
    using Version = BOOL (*)(void *);
    auto info = (Fill)GetProcAddressW(core, L"GetSystemInfo");
    auto memory = (Fill)GetProcAddressW(core, L"GlobalMemoryStatus");
    auto version = (Version)GetProcAddressW(core, L"GetVersionExW");
    if (info) {
      DWORD system[9] = {};
      info(system);
      send("cpuCores", system[5]);
    }
    if (memory) {
      DWORD mem[8] = {32};
      memory(mem);
      send("ramTotal", mem[2] >> 20);
      send("ramFree", mem[3] >> 20);
    }
    DWORD os[69] = {276};
    if (version && version(os)) {
      send("osMajor", os[1]);
      send("osMinor", os[2]);
      send("osBuild", os[3]);
    }
  }
  bool sgx = ihu_file_exists(L"\\Windows\\DDI_SGX.dll");
  bool rgx = ihu_file_exists(L"\\Windows\\DDI_RGX.dll");
  send("gpuType", sgx == rgx ? 0 : sgx ? 1 : 2);
  DWORD available[2] = {}, total[2] = {}, freeSpace[2] = {};
  bool ok = GetDiskFreeSpaceExW(directory, available, total, freeSpace);
  send("diskFree", ok ? int((available[1] << 12) | (available[0] >> 20)) : -1);
}

int read_vehicle_config()
{
  // Same five non-identifying configuration getters as SPAppstore/pl_car. No VIN.
  HANDLE lib = LoadLibraryW(L"AppSettingLib.dll");
  if (!lib) return 1;
  using Make = void *(*)(void *);
  using Drop = void (*)(void *);
  using Getter = unsigned (*)(void *);
  auto make = (Make)GetProcAddressW(lib, L"??0APS_SystemSetting@@QAA@XZ");
  auto drop = (Drop)GetProcAddressW(lib, L"??1APS_SystemSetting@@UAA@XZ");
  if (!make || !drop) return 2;
  static DWORD room[256];
  make(room);
  auto get = [lib](const wchar_t *name) {
    auto fn = (Getter)GetProcAddressW(lib, name);
    return fn ? int(fn(room) & 255) : -1;
  };
  CarConfig config = {
    get(L"?GetVehicleType@APS_SharedMemoryCarConfigGetter@@QAAEXZ"),
    get(L"?GetEngine@APS_SharedMemoryCarConfigGetter@@QAAEXZ"),
    get(L"?GetPropulsionType@APS_SharedMemoryCarConfigGetter@@QAAEXZ"),
    get(L"?GetGearbox@APS_SharedMemoryCarConfigGetter@@QAAEXZ"),
    get(L"?GetIHULevel@APS_SharedMemoryCarConfigGetter@@QAAEXZ"), 0
  };
  drop(room);
  HANDLE map = CreateFileMappingW(INVALID_HANDLE_VALUE, 0, PAGE_READWRITE, 0, sizeof(config), configName);
  if (!map) return 3;
  auto output = static_cast<CarConfig *>(MapViewOfFile(map, FILE_MAP_ALL_ACCESS, 0, 0, sizeof(config)));
  if (!output) return 4;
  *output = config;
  __atomic_store_n(&output->ready, 1u, __ATOMIC_RELEASE);
  CloseHandle(map);
  return 0;
}

void monitor_archive()
{
  if (archive()) {
    dirty = true;
    send("storageError", !save());
    publish(send);
  }
}

void monitor_browse() { browse(); publish(send); }
void monitor_stop() { if (!save()) ihu_log(L"[monitor] could not save trip history"); }
