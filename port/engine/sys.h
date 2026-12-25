// Threads, files and the clock: the few things that differ between the console and the test build.
#pragma once
#include <stdint.h>
#include <stddef.h>
#include <string>
#ifdef __vita__
#include <psp2/kernel/threadmgr.h>
#include <psp2/io/fcntl.h>
struct Mutex { SceUID h; Mutex() { h = sceKernelCreateMutex("m", 0, 0, nullptr); } void lock() { sceKernelLockMutex(h, 1, nullptr); } void unlock() { sceKernelUnlockMutex(h, 1); } };
struct Sem { SceUID h; Sem() { h = sceKernelCreateSema("s", 0, 0, 0x7fffffff, nullptr); } void post() { sceKernelSignalSema(h, 1); } void wait() { sceKernelWaitSema(h, 1, nullptr); } bool poll() { return sceKernelPollSema(h, 1) >= 0; } }; static inline void nap() { sceKernelDelayThread(200); }
#else
#include <fcntl.h>
#include <unistd.h>
#include <mutex>
#include <condition_variable>
#include <thread>
struct Mutex { std::mutex m; void lock() { m.lock(); } void unlock() { m.unlock(); } };
struct Sem { std::mutex m; std::condition_variable c; int n = 0; void post() { std::lock_guard<std::mutex> l(m); n++; c.notify_one(); } void wait() { std::unique_lock<std::mutex> l(m); c.wait(l, [&] { return n > 0; }); n--; } bool poll() { std::lock_guard<std::mutex> l(m); return n > 0 && n--; } }; static inline void nap() { std::this_thread::yield(); }
#endif
// a data file, read at given positions; opened again when reading fails, because the console may close files while it sleeps
struct DataFile {
  std::string name; int fd = -1; int64_t size = 0;
#ifdef __vita__
  static int64_t rd(int f, void* d, size_t n, int64_t at) { return sceIoPread(f, d, n, at); } static void shut(int f) { sceIoClose(f); } bool reopen() { close_(); fd = sceIoOpen(name.c_str(), SCE_O_RDONLY, 0); if (fd < 0) return false; size = sceIoLseek(fd, 0, SCE_SEEK_END); return true; }
#else
  static int64_t rd(int f, void* d, size_t n, int64_t at) { return pread(f, d, n, at); } static void shut(int f) { ::close(f); } bool reopen() { close_(); fd = ::open(name.c_str(), O_RDONLY); if (fd < 0) return false; size = lseek(fd, 0, SEEK_END); return true; }
#endif
  bool open(const std::string& n) { name = n; return reopen(); } void close_() { if (fd >= 0) shut(fd); fd = -1; }
  bool read(int64_t at, void* d, size_t n) { for (int k = 0; k < 2; k++) { size_t got = 0; while (fd >= 0 && got < n) { int64_t r = rd(fd, (char*)d + got, n - got, at + (int64_t)got); if (r <= 0) break; got += (size_t)r; } if (got == n) return true; if (!reopen()) return false; } return false; }
};
struct Lock { Mutex& m; Lock(Mutex& x) : m(x) { m.lock(); } ~Lock() { m.unlock(); } };
enum { T_LOADER, T_AUDIO, T_DISK }; void sys_thread(void (*fn)(), int kind); // starts a background thread
void* sys_block(size_t n); /* a large piece of memory for good; null: there is not that much */ size_t sys_spare(); // how much there is for such pieces
