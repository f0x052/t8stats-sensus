#pragma once
#include <ihu/ihu.h>
#include "qt_min.h"

inline void *operator new(unsigned int, void *p) { return p; }

extern const QMetaObject *const qobject_meta_import __asm__("__imp_?staticMetaObject@QObject@@2UQMetaObject@@B");

class StoreShell;
StoreShell *shell_start(QQuickView *view);
void shell_qml_loaded(StoreShell *shell);
extern bool g_shown;
extern wchar_t g_base[260];
void monitor_start(QObject *root);
void monitor_diagnostics();
int read_vehicle_config();
void monitor_archive();
void monitor_browse();
void monitor_stop();
