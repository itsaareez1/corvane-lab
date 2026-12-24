/* SPOILERS. TV200 Service Tool, the Windows program from the CD. */
#include <windows.h>
#include <stdio.h>

static __declspec(noinline) unsigned code_for(const wchar_t *s)
{
    unsigned c = 0x1d0f;
    for (; *s; s++)
        c = (c * 31 + (*s - '0')) & 0xffff;
    return c ^ 0x4e56;
}

int WINAPI WinMain(HINSTANCE me, HINSTANCE old, LPSTR args, int show)
{
    wchar_t serial[16], text[80];
    DWORD size = sizeof serial;

    if (RegGetValueW(HKEY_CURRENT_USER, L"Software\\Tyngdal\\TV200",
                     L"Serial", RRF_RT_REG_SZ, NULL, serial, &size)) {
        MessageBoxW(NULL, L"Connect the box first.", L"TV200 Service",
                    MB_ICONWARNING);
        return 1;
    }
    _snwprintf(text, 80, L"Service code for %ls: %05u", serial,
               code_for(serial));
    MessageBoxW(NULL, text, L"TV200 Service", MB_OK);
    return 0;
}
