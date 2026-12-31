#ifdef _WIN32
/* Windows 11 moves a program whose window is hidden to the slow cores, to save power. Ask it not to. */
static void full_speed() { struct { unsigned long version, control, state; } p = {1, 1, 0}; typedef int(__stdcall * Set)(void *, int, void *, unsigned long); HMODULE k = GetModuleHandleA("kernel32.dll"); Set f = k ? (Set)(void *)GetProcAddress(k, "SetProcessInformation") : 0; if (f) f(GetCurrentProcess(), 4, &p, sizeof p); }
#endif
