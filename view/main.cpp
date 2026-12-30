#include "view.h"
#include "args.h"
#include "../ihu/applog.h"

void operator delete(void *) noexcept {}
void operator delete(void *, unsigned int) noexcept {}

wchar_t g_base[260];

static QString qs(const wchar_t *s)
{
  return QString::fromWCharArray((const ushort_t *)s, (int)ihu_wcslen(s));
}

static void qt_message(QtMsgType type, const QMessageLogContext &, const QString &text)
{
  ihu_log(L"[qt %d] %s", (int)type, (const wchar_t *)text.utf16());
}

extern "C" int ihu_main(void)
{
  static prog_args args;
  wchar_t dir[260], path[320];
  int n = (int)GetModuleFileNameW(0, dir, 260);
  if (n <= 0 || n >= 260) return 1;
  args_get(&args);
  static const char configArg[] = "--vehicle-config";
  if (args.argc == 2 && !memcmp(args.argv[1], configArg, sizeof(configArg)))
    return read_vehicle_config();
  while (n > 0 && dir[n - 1] != L'\\') n--;
  dir[n] = 0;
  int base = n - 1;
  while (base > 0 && dir[base - 1] != L'\\') base--;
  for (int i = 0; i < base; i++) g_base[i] = dir[i];
  g_base[base] = 0;

  applog_start(L"\\HDD3", L"T8StatsSensus", L"view");
  ihu_log_also = applog_write;
  ihu_log(L"T8StatsSensus starting");
  qInstallMessageHandler(qt_message);
  new (ihu_alloc(1024)) QGuiApplication(args.argc, args.argv, 0x050100);
  QQuickView *view = new (ihu_alloc(1024)) QQuickView(0);
  view->setResizeMode(QQuickView::SizeRootObjectToView);
  QSurfaceFormat format = view->window()->requestedFormat();
  view->window()->setFormat(format);
  view->window()->resize(768, 1024);
  view->quickWindow()->setColor(QColor(Qt::transparent));
  view->quickWindow()->setClearBeforeRendering(true);

  StoreShell *shell = shell_start(view);
  wsprintfW(path, L"%sqml\\main.qml", dir);
  view->setSource(QUrl::fromLocalFile(qs(path)));
  if (!view->rootObject()) {
    ihu_log(L"ERROR: could not load main.qml");
    return 2;
  }
  monitor_start(reinterpret_cast<QObject *>(view->rootObject()));
  shell_qml_loaded(shell);
  int result = QGuiApplication::exec();
  monitor_stop();
  return result;
}
