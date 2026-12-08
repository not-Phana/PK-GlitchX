using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using IOPath = System.IO.Path;
using System.Runtime.InteropServices;
using System.Text;
using System.Web.Script.Serialization;
using System.Windows;
using System.Windows.Controls;
using System.Windows.Data;
using System.Windows.Documents;
using System.Windows.Input;
using System.Windows.Interop;
using System.Windows.Media;
using System.Windows.Media.Animation;
using System.Windows.Media.Effects;
using System.Windows.Media.Imaging;
using System.Windows.Shapes;
using System.Windows.Threading;
using Microsoft.Win32;
using Drawing = System.Drawing;
using Forms = System.Windows.Forms;

namespace PKGlitchX
{
    internal static class Native
    {
        public const int GWL_HWNDPARENT = -8;
        public const int WM_WINDOWPOSCHANGED = 0x0047;
        public const int WM_ERASEBKGND = 0x0014;
        public const int WM_MOUSEACTIVATE = 0x0021;
        public const int WM_NCHITTEST = 0x0084;

        public const int WS_POPUP = unchecked((int)0x80000000);
        public const int WS_DISABLED = 0x08000000;
        public const int WS_EX_TRANSPARENT = 0x00000020;
        public const int WS_EX_TOOLWINDOW = 0x00000080;
        public const int WS_EX_NOACTIVATE = 0x08000000;

        public const uint SWP_NOSIZE = 0x0001;
        public const uint SWP_NOMOVE = 0x0002;
        public const uint SWP_NOZORDER = 0x0004;
        public const uint SWP_NOACTIVATE = 0x0010;
        public const uint SWP_SHOWWINDOW = 0x0040;
        public const uint SWP_NOOWNERZORDER = 0x0200;

        public const int DWMWA_WINDOW_CORNER_PREFERENCE = 33;
        public const int DWMWCP_DONOTROUND = 1;

        public const int WCA_ACCENT_POLICY = 19;
        public const int ACCENT_DISABLED = 0;
        public const int ACCENT_ENABLE_BLURBEHIND = 3;
        public const int ACCENT_ENABLE_ACRYLICBLURBEHIND = 4;

        public const int SPI_SETCURSORS = 0x0057;
        public const int SPIF_SENDCHANGE = 0x0002;

        public const uint IMAGE_CURSOR = 2;
        public const uint LR_LOADFROMFILE = 0x0010;
        public const uint DI_NORMAL = 0x0003;

        [StructLayout(LayoutKind.Sequential)]
        public struct POINT { public int X; public int Y; }

        [StructLayout(LayoutKind.Sequential)]
        public struct RECT { public int Left, Top, Right, Bottom; }

        [StructLayout(LayoutKind.Sequential)]
        public struct WINDOWPOS
        {
            public IntPtr hwnd;
            public IntPtr hwndInsertAfter;
            public int x, y, cx, cy;
            public uint flags;
        }

        [StructLayout(LayoutKind.Sequential)]
        public struct ACCENT_POLICY
        {
            public int AccentState;
            public int AccentFlags;
            public uint GradientColor;
            public int AnimationId;
        }

        [StructLayout(LayoutKind.Sequential)]
        public struct WINDOWCOMPOSITIONATTRIBDATA
        {
            public int Attribute;
            public IntPtr Data;
            public int SizeOfData;
        }

        [DllImport("user32.dll", SetLastError = true)]
        public static extern int SetWindowCompositionAttribute(IntPtr hwnd, ref WINDOWCOMPOSITIONATTRIBDATA data);

        [DllImport("dwmapi.dll")]
        public static extern int DwmSetWindowAttribute(IntPtr hwnd, int attr, ref int attrValue, int attrSize);

        [DllImport("user32.dll", SetLastError = true)]
        public static extern bool SetWindowPos(IntPtr hWnd, IntPtr hWndInsertAfter, int X, int Y, int cx, int cy, uint uFlags);

        [DllImport("user32.dll")]
        public static extern bool GetWindowRect(IntPtr hWnd, out RECT lpRect);

        [DllImport("user32.dll")]
        public static extern bool IsWindow(IntPtr hWnd);

        [DllImport("user32.dll")]
        public static extern int SetWindowRgn(IntPtr hWnd, IntPtr hRgn, bool bRedraw);

        [DllImport("gdi32.dll")]
        public static extern IntPtr CreatePolygonRgn(POINT[] lppt, int cPoints, int fnPolyFillMode);

        [DllImport("gdi32.dll")]
        public static extern bool DeleteObject(IntPtr hObject);

        [DllImport("user32.dll", EntryPoint = "SetWindowLong")]
        private static extern int SetWindowLong32(IntPtr hWnd, int nIndex, int dwNewLong);

        [DllImport("user32.dll", EntryPoint = "SetWindowLongPtr")]
        private static extern IntPtr SetWindowLongPtr64(IntPtr hWnd, int nIndex, IntPtr dwNewLong);

        public static void SetOwner(IntPtr hwnd, IntPtr owner)
        {
            if (IntPtr.Size == 8) SetWindowLongPtr64(hwnd, GWL_HWNDPARENT, owner);
            else SetWindowLong32(hwnd, GWL_HWNDPARENT, owner.ToInt32());
        }

        [DllImport("user32.dll", SetLastError = true)]
        public static extern bool SystemParametersInfo(int uiAction, int uiParam, IntPtr pvParam, int fWinIni);

        [DllImport("user32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
        public static extern IntPtr LoadImage(IntPtr hInst, string lpszName, uint uType, int cxDesired, int cyDesired, uint fuLoad);

        [DllImport("user32.dll", SetLastError = true)]
        public static extern IntPtr CreateIconFromResourceEx(byte[] presbits, uint dwResSize, bool fIcon, uint dwVer, int cxDesired, int cyDesired, uint Flags);

        [DllImport("user32.dll", SetLastError = true)]
        public static extern bool DrawIconEx(IntPtr hdc, int xLeft, int yTop, IntPtr hIcon, int cxWidth, int cyHeight, int istepIfAniCur, IntPtr hbrFlickerFreeDraw, uint diFlags);

        [DllImport("user32.dll")]
        public static extern bool DestroyCursor(IntPtr hCursor);

        public static bool ApplyAccent(IntPtr hwnd, int accentState, Drawing.Color tint)
        {
            uint col = ((uint)tint.A << 24) | ((uint)tint.B << 16) | ((uint)tint.G << 8) | (uint)tint.R;
            var policy = new ACCENT_POLICY
            {
                AccentState = accentState,
                AccentFlags = 2,
                GradientColor = col,
                AnimationId = 0
            };
            int sz = Marshal.SizeOf(typeof(ACCENT_POLICY));
            IntPtr ptr = Marshal.AllocHGlobal(sz);
            try
            {
                Marshal.StructureToPtr(policy, ptr, false);
                var data = new WINDOWCOMPOSITIONATTRIBDATA
                {
                    Attribute = WCA_ACCENT_POLICY,
                    Data = ptr,
                    SizeOfData = sz
                };
                return SetWindowCompositionAttribute(hwnd, ref data) != 0;
            }
            finally
            {
                Marshal.FreeHGlobal(ptr);
            }
        }
    }

    internal sealed class GlassBackdrop : Forms.NativeWindow, IDisposable
    {
        private IntPtr _owner = IntPtr.Zero;
        private readonly Drawing.Color _tint;
        private int _lastW = -1;
        private int _lastH = -1;
        private int _lastX = int.MinValue;
        private int _lastY = int.MinValue;

        public GlassBackdrop(Drawing.Color tint)
        {
            _tint = tint;
        }

        public bool Create(IntPtr owner, int x, int y, int w, int h, Native.POINT[] poly)
        {
            _owner = owner;
            var cp = new Forms.CreateParams();
            cp.Style = Native.WS_POPUP | Native.WS_DISABLED;
            cp.ExStyle = Native.WS_EX_TRANSPARENT | Native.WS_EX_TOOLWINDOW | Native.WS_EX_NOACTIVATE;
            cp.X = x;
            cp.Y = y;
            cp.Width = w;
            cp.Height = h;
            CreateHandle(cp);
            if (Handle == IntPtr.Zero) return false;

            _lastX = x;
            _lastY = y;
            int noRound = Native.DWMWCP_DONOTROUND;
            Native.DwmSetWindowAttribute(Handle, Native.DWMWA_WINDOW_CORNER_PREFERENCE, ref noRound, 4);
            UpdateRegion(poly, w, h);
            Native.SetOwner(owner, Handle);
            Native.ApplyAccent(Handle, Native.ACCENT_ENABLE_ACRYLICBLURBEHIND, _tint);
            Native.SetWindowPos(Handle, owner, x, y, w, h,
                Native.SWP_NOACTIVATE | Native.SWP_NOOWNERZORDER | Native.SWP_SHOWWINDOW);
            return true;
        }

        protected override void WndProc(ref Forms.Message m)
        {
            if (m.Msg == Native.WM_NCHITTEST)
            {
                m.Result = (IntPtr)(-1);
                return;
            }
            if (m.Msg == Native.WM_MOUSEACTIVATE)
            {
                m.Result = (IntPtr)3;
                return;
            }
            if (m.Msg == Native.WM_ERASEBKGND)
            {
                m.Result = (IntPtr)1;
                return;
            }
            base.WndProc(ref m);
        }

        public void UpdateRegion(Native.POINT[] poly, int w, int h)
        {
            if (Handle == IntPtr.Zero || poly == null || poly.Length < 3) return;
            if (_lastW == w && _lastH == h) return;
            _lastW = w;
            _lastH = h;
            IntPtr rgn = Native.CreatePolygonRgn(poly, poly.Length, 1);
            if (rgn != IntPtr.Zero)
            {
                if (Native.SetWindowRgn(Handle, rgn, true) == 0)
                    Native.DeleteObject(rgn);
            }
        }

        public void SyncMove(int x, int y)
        {
            if (Handle == IntPtr.Zero || !Native.IsWindow(Handle)) return;
            if (_lastX == x && _lastY == y) return;
            _lastX = x;
            _lastY = y;
            Native.SetWindowPos(Handle, IntPtr.Zero, x, y, 0, 0,
                Native.SWP_NOSIZE | Native.SWP_NOZORDER | Native.SWP_NOACTIVATE | Native.SWP_NOOWNERZORDER);
        }

        public void SyncZOrderAndVisible(bool visible, int x, int y)
        {
            if (Handle == IntPtr.Zero || !Native.IsWindow(Handle)) return;
            _lastX = x;
            _lastY = y;
            Native.SetWindowPos(Handle, _owner, x, y, 0, 0,
                Native.SWP_NOSIZE | Native.SWP_NOACTIVATE | Native.SWP_NOOWNERZORDER | (visible ? Native.SWP_SHOWWINDOW : 0x0080u));
        }

        public void Dispose()
        {
            if (Handle != IntPtr.Zero)
            {
                if (_owner != IntPtr.Zero && Native.IsWindow(_owner))
                    Native.SetOwner(_owner, IntPtr.Zero);
                if (Native.IsWindow(Handle))
                    DestroyHandle();
            }
        }
    }

    internal sealed class AppSettings
    {
        public string theme = "crimson";
        public bool animations = true;
        public double speed = 1.0;
        public bool active = true;
    }

    internal static class CursorBackend
    {
        public static readonly string AppDir = FindAppDir();
        public static readonly string PackCrimson = IOPath.Combine(AppDir, "PK_Glitch_Cursors");
        public static readonly string PackBlue = IOPath.Combine(AppDir, "PK_Glitch_Cursors_Blue");
        public static readonly string PackInferno = IOPath.Combine(AppDir, "PK_Glitch_Cursors_Inferno");
        public static readonly string PackSky = IOPath.Combine(AppDir, "PK_Glitch_Cursors_Sky");
        public static readonly string ExtIconsDir = IOPath.Combine(AppDir, "PK_Glitch_Extension", "icons");
        public static readonly string ActiveDir = IOPath.Combine(
            Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
            "PK_Glitch_Cursors_Active");
        public static readonly string SettingsPath = IOPath.Combine(ActiveDir, "settings.json");

        public static readonly Tuple<string, string>[] WindowsSlots = new[]
        {
            Tuple.Create("Arrow", "normal.cur"),
            Tuple.Create("Help", "help.cur"),
            Tuple.Create("AppStarting", "working.ani"),
            Tuple.Create("Wait", "busy.ani"),
            Tuple.Create("Crosshair", "precision.cur"),
            Tuple.Create("IBeam", "text.cur"),
            Tuple.Create("NWPen", "handwriting.cur"),
            Tuple.Create("No", "unavailable.cur"),
            Tuple.Create("SizeNS", "resize_ns.cur"),
            Tuple.Create("SizeWE", "resize_ew.cur"),
            Tuple.Create("SizeNWSE", "resize_nwse.cur"),
            Tuple.Create("SizeNESW", "resize_nesw.cur"),
            Tuple.Create("SizeAll", "move.cur"),
            Tuple.Create("UpArrow", "alternate.cur"),
            Tuple.Create("Hand", "link.cur"),
            Tuple.Create("Pin", "location.cur"),
            Tuple.Create("Person", "person.cur"),
        };

        private static readonly Tuple<string, string>[] WindowsDefaults = new[]
        {
            Tuple.Create("Arrow", @"%SystemRoot%\cursors\aero_arrow.cur"),
            Tuple.Create("Help", @"%SystemRoot%\cursors\aero_helpsel.cur"),
            Tuple.Create("AppStarting", @"%SystemRoot%\cursors\aero_working.ani"),
            Tuple.Create("Wait", @"%SystemRoot%\cursors\aero_busy.ani"),
            Tuple.Create("Crosshair", ""),
            Tuple.Create("IBeam", ""),
            Tuple.Create("NWPen", @"%SystemRoot%\cursors\aero_pen.cur"),
            Tuple.Create("No", @"%SystemRoot%\cursors\aero_unavail.cur"),
            Tuple.Create("SizeNS", @"%SystemRoot%\cursors\aero_ns.cur"),
            Tuple.Create("SizeWE", @"%SystemRoot%\cursors\aero_ew.cur"),
            Tuple.Create("SizeNWSE", @"%SystemRoot%\cursors\aero_nwse.cur"),
            Tuple.Create("SizeNESW", @"%SystemRoot%\cursors\aero_nesw.cur"),
            Tuple.Create("SizeAll", @"%SystemRoot%\cursors\aero_move.cur"),
            Tuple.Create("UpArrow", @"%SystemRoot%\cursors\aero_up.cur"),
            Tuple.Create("Hand", @"%SystemRoot%\cursors\aero_link.cur"),
            Tuple.Create("Pin", @"%SystemRoot%\cursors\aero_pin.cur"),
            Tuple.Create("Person", @"%SystemRoot%\cursors\aero_person.cur"),
        };

        private static string FindAppDir()
        {
            try
            {
                string asmDir = IOPath.GetDirectoryName(typeof(CursorBackend).Assembly.Location);
                if (!string.IsNullOrEmpty(asmDir) && Directory.Exists(IOPath.Combine(asmDir, "PK_Glitch_Cursors")))
                    return asmDir;
            }
            catch { }
            string exeDir = AppDomain.CurrentDomain.BaseDirectory.TrimEnd('\\');
            if (Directory.Exists(IOPath.Combine(exeDir, "PK_Glitch_Cursors"))) return exeDir;
            string cwd = Directory.GetCurrentDirectory();
            if (Directory.Exists(IOPath.Combine(cwd, "PK_Glitch_Cursors"))) return cwd;
            return exeDir;
        }

        public static AppSettings LoadSettings()
        {
            var cfg = new AppSettings();
            try
            {
                if (File.Exists(SettingsPath))
                {
                    var js = new JavaScriptSerializer();
                    var parsed = js.Deserialize<AppSettings>(File.ReadAllText(SettingsPath, Encoding.UTF8));
                    if (parsed != null) return parsed;
                }
            }
            catch { }
            return cfg;
        }

        public static void SaveSettings(AppSettings cfg)
        {
            Directory.CreateDirectory(ActiveDir);
            var js = new JavaScriptSerializer();
            File.WriteAllText(SettingsPath, js.Serialize(cfg), Encoding.UTF8);
        }

        public static List<byte[]> ExtractAniFrames(string path, out List<uint> rates)
        {
            byte[] data = File.ReadAllBytes(path);
            var blobs = new List<byte[]>();
            rates = new List<uint>();
            int pos = 12;
            while (pos + 8 <= data.Length)
            {
                string cid = Encoding.ASCII.GetString(data, pos, 4);
                int csz = BitConverter.ToInt32(data, pos + 4);
                int payloadPos = pos + 8;
                if (payloadPos + csz > data.Length) break;

                if (cid == "rate")
                {
                    int cnt = csz / 4;
                    for (int i = 0; i < cnt; i++)
                        rates.Add(BitConverter.ToUInt32(data, payloadPos + i * 4));
                }
                else if (cid == "LIST" && csz >= 4 && Encoding.ASCII.GetString(data, payloadPos, 4) == "fram")
                {
                    int fp = payloadPos + 4;
                    int listEnd = payloadPos + csz;
                    while (fp + 8 <= listEnd)
                    {
                        string icid = Encoding.ASCII.GetString(data, fp, 4);
                        int isz = BitConverter.ToInt32(data, fp + 4);
                        if (fp + 8 + isz > listEnd) break;
                        if (icid == "icon")
                        {
                            var b = new byte[isz];
                            Buffer.BlockCopy(data, fp + 8, b, 0, isz);
                            blobs.Add(b);
                        }
                        fp += 8 + isz + (isz % 2);
                    }
                }
                pos += 8 + csz + (csz % 2);
            }
            if (rates.Count == 0 && blobs.Count > 0)
            {
                for (int i = 0; i < blobs.Count; i++) rates.Add(4);
            }
            return blobs;
        }

        private static byte[] RiffChunk(string cid, byte[] payload)
        {
            int pad = payload.Length % 2;
            var outBuf = new byte[8 + payload.Length + pad];
            Encoding.ASCII.GetBytes(cid, 0, 4, outBuf, 0);
            Buffer.BlockCopy(BitConverter.GetBytes(payload.Length), 0, outBuf, 4, 4);
            Buffer.BlockCopy(payload, 0, outBuf, 8, payload.Length);
            return outBuf;
        }

        private static void WriteRetimedAni(string srcAni, string dstAni, bool animations, double speed)
        {
            List<uint> rates;
            var blobs = ExtractAniFrames(srcAni, out rates);
            if (blobs.Count == 0)
            {
                File.Copy(srcAni, dstAni, true);
                return;
            }
            var useBlobs = animations ? blobs : new List<byte[]> { blobs[0] };
            var newRates = new List<uint>();
            if (!animations) newRates.Add(60);
            else
            {
                double s = Math.Max(0.25, speed);
                foreach (uint r in rates) newRates.Add((uint)Math.Max(1, (int)Math.Round(r / s)));
            }

            int n = useBlobs.Count;
            using (var iconMs = new MemoryStream())
            {
                foreach (var b in useBlobs)
                {
                    var ch = RiffChunk("icon", b);
                    iconMs.Write(ch, 0, ch.Length);
                }
                byte[] framPayload;
                using (var fm = new MemoryStream())
                {
                    var tag = Encoding.ASCII.GetBytes("fram");
                    fm.Write(tag, 0, 4);
                    var ic = iconMs.ToArray();
                    fm.Write(ic, 0, ic.Length);
                    framPayload = fm.ToArray();
                }
                byte[] framList = RiffChunk("LIST", framPayload);

                uint[] anihVals = { 36, (uint)n, (uint)n, 0, 0, 0, 0, newRates[0], 0x0003 };
                byte[] anihBuf = new byte[36];
                for (int i = 0; i < 9; i++) Buffer.BlockCopy(BitConverter.GetBytes(anihVals[i]), 0, anihBuf, i * 4, 4);
                byte[] anih = RiffChunk("anih", anihBuf);

                byte[] rateBuf = new byte[n * 4];
                for (int i = 0; i < n; i++) Buffer.BlockCopy(BitConverter.GetBytes(newRates[i]), 0, rateBuf, i * 4, 4);
                byte[] rate = RiffChunk("rate", rateBuf);

                byte[] seqBuf = new byte[n * 4];
                for (int i = 0; i < n; i++) Buffer.BlockCopy(BitConverter.GetBytes((uint)i), 0, seqBuf, i * 4, 4);
                byte[] seq = RiffChunk("seq ", seqBuf);

                using (var body = new MemoryStream())
                {
                    var acon = Encoding.ASCII.GetBytes("ACON");
                    body.Write(acon, 0, 4);
                    body.Write(anih, 0, anih.Length);
                    body.Write(rate, 0, rate.Length);
                    body.Write(seq, 0, seq.Length);
                    body.Write(framList, 0, framList.Length);
                    byte[] bodyArr = body.ToArray();
                    byte[] full = RiffChunk("RIFF", bodyArr);
                    File.WriteAllBytes(dstAni, full);
                }
            }
        }

        public static string GetPackDir(string themeKey)
        {
            if (themeKey == "blue") return PackBlue;
            if (themeKey == "inferno") return PackInferno;
            if (themeKey == "sky") return PackSky;
            return PackCrimson;
        }

        public static bool Apply(string themeKey, bool animations, double speed)
        {
            string srcDir = GetPackDir(themeKey);
            if (!Directory.Exists(srcDir)) throw new DirectoryNotFoundException("Pack folder missing: " + srcDir);
            Directory.CreateDirectory(ActiveDir);

            var schemePaths = new List<string>();
            foreach (var slot in WindowsSlots)
            {
                string src = IOPath.Combine(srcDir, slot.Item2);
                string dst = IOPath.Combine(ActiveDir, slot.Item2);
                if (slot.Item2.EndsWith(".ani", StringComparison.OrdinalIgnoreCase))
                    WriteRetimedAni(src, dst, animations, speed);
                else
                    File.Copy(src, dst, true);
            }

            using (var key = Registry.CurrentUser.CreateSubKey(@"Control Panel\Cursors"))
            {
                key.SetValue("", "PK GlitchX", RegistryValueKind.String);
                key.SetValue("Scheme Source", 1, RegistryValueKind.DWord);
                foreach (var slot in WindowsSlots)
                {
                    string full = IOPath.Combine(ActiveDir, slot.Item2);
                    var kind = (slot.Item1 == "Pin" || slot.Item1 == "Person")
                        ? RegistryValueKind.ExpandString
                        : RegistryValueKind.String;
                    key.SetValue(slot.Item1, full, kind);
                    schemePaths.Add(full);
                }
            }
            using (var skey = Registry.CurrentUser.CreateSubKey(@"Control Panel\Cursors\Schemes"))
            {
                skey.SetValue("PK GlitchX", string.Join(",", schemePaths), RegistryValueKind.String);
            }

            SaveSettings(new AppSettings { theme = themeKey, animations = animations, speed = speed, active = true });
            return Native.SystemParametersInfo(Native.SPI_SETCURSORS, 0, IntPtr.Zero, Native.SPIF_SENDCHANGE);
        }

        public static bool RestoreDefaults()
        {
            using (var key = Registry.CurrentUser.CreateSubKey(@"Control Panel\Cursors"))
            {
                key.SetValue("", "Windows Default", RegistryValueKind.String);
                key.SetValue("Scheme Source", 2, RegistryValueKind.DWord);
                foreach (var slot in WindowsDefaults)
                {
                    if (!string.IsNullOrEmpty(slot.Item2))
                    {
                        var kind = slot.Item2.Contains("%SystemRoot%")
                            ? RegistryValueKind.ExpandString
                            : RegistryValueKind.String;
                        key.SetValue(slot.Item1, slot.Item2, kind);
                    }
                    else
                    {
                        key.DeleteValue(slot.Item1, false);
                    }
                }
            }
            var cfg = LoadSettings();
            cfg.active = false;
            SaveSettings(cfg);
            return Native.SystemParametersInfo(Native.SPI_SETCURSORS, 0, IntPtr.Zero, Native.SPIF_SENDCHANGE);
        }

        public static BitmapSource CursorHandleToBitmapSource(IntPtr hCur, int size = 32)
        {
            if (hCur == IntPtr.Zero) return null;
            using (var bmp = new Drawing.Bitmap(size, size, Drawing.Imaging.PixelFormat.Format32bppPArgb))
            {
                using (var g = Drawing.Graphics.FromImage(bmp))
                {
                    g.Clear(Drawing.Color.Transparent);
                    IntPtr hdc = g.GetHdc();
                    try
                    {
                        Native.DrawIconEx(hdc, 0, 0, hCur, size, size, 0, IntPtr.Zero, Native.DI_NORMAL);
                    }
                    finally
                    {
                        g.ReleaseHdc(hdc);
                    }
                }
                IntPtr hBmp = bmp.GetHbitmap(Drawing.Color.FromArgb(0));
                try
                {
                    var bs = Imaging.CreateBitmapSourceFromHBitmap(
                        hBmp, IntPtr.Zero, Int32Rect.Empty, BitmapSizeOptions.FromEmptyOptions());
                    bs.Freeze();
                    return bs;
                }
                finally
                {
                    Native.DeleteObject(hBmp);
                }
            }
        }

        public static BitmapSource LoadCursorPreview(string themeKey, string fileName, int size = 32)
        {
            string dir = GetPackDir(themeKey);
            string full = IOPath.Combine(dir, fileName);
            if (!File.Exists(full)) return null;
            IntPtr h = Native.LoadImage(IntPtr.Zero, full, Native.IMAGE_CURSOR, size, size, Native.LR_LOADFROMFILE);
            if (h == IntPtr.Zero) return null;
            try { return CursorHandleToBitmapSource(h, size); }
            finally { Native.DestroyCursor(h); }
        }

        public static List<BitmapSource> LoadAniPreviewFrames(string themeKey, string fileName, out int intervalMs)
        {
            intervalMs = 66;
            string dir = GetPackDir(themeKey);
            string full = IOPath.Combine(dir, fileName);
            var list = new List<BitmapSource>();
            if (!File.Exists(full)) return list;
            List<uint> rates;
            var blobs = ExtractAniFrames(full, out rates);
            if (rates.Count > 0) intervalMs = Math.Max(16, (int)(rates[0] * 16));
            foreach (var icoBytes in blobs)
            {
                // Extract first cursor frame directly by passing temp .cur if CreateIconFromResourceEx needs BITMAPINFOHEADER
                try
                {
                    string tmp = IOPath.Combine(IOPath.GetTempPath(), "pkgx_prev_" + Guid.NewGuid().ToString("N") + ".cur");
                    File.WriteAllBytes(tmp, icoBytes);
                    IntPtr h = Native.LoadImage(IntPtr.Zero, tmp, Native.IMAGE_CURSOR, 32, 32, Native.LR_LOADFROMFILE);
                    try { File.Delete(tmp); } catch { }
                    if (h != IntPtr.Zero)
                    {
                        var bs = CursorHandleToBitmapSource(h, 32);
                        Native.DestroyCursor(h);
                        if (bs != null) list.Add(bs);
                    }
                }
                catch { }
            }
            return list;
        }
    }

    internal sealed class MainFrameWindow : Window
    {
        // CAPRI Exact Design Palette (extracted from CapriCore.dll)
        private static Color C(byte a, byte r, byte g, byte b) { return Color.FromArgb(a, r, g, b); }
        private static Color C(byte r, byte g, byte b) { return Color.FromRgb(r, g, b); }
        private static SolidColorBrush B(Color c) { var br = new SolidColorBrush(c); br.Freeze(); return br; }

        private static readonly Color ColPanelFrost = C(205, 36, 14, 20);   // Rich 80% translucent wine directly over desktop
        private static readonly Color ColEdge = C(232, 66, 70);            // #E84246
        private static readonly Color ColHeadInk = C(240, 90, 94);         // #F05A5E
        private static readonly Color ColCapriInk = C(240, 96, 90);        // #F0605A
        private static readonly Color ColSpine = C(238, 90, 82);           // #EE5A52
        private static readonly Color ColTitleInk = C(245, 128, 120);      // #F58078
        private static readonly Color ColInk = C(255, 138, 132);           // #FF8A84
        private static readonly Color ColRed = C(255, 95, 88);             // #FF5F58
        private static readonly Color ColLightCoral = C(255, 179, 172);    // #FFB3AC
        private static readonly Color ColDim = C(198, 124, 118);           // #C67C76
        private static readonly Color ColFaint = C(168, 105, 102);         // #A86966
        private static readonly Color ColWhite = C(242, 236, 238);         // #F2ECEE
        private static readonly Color ColCyan = C(94, 240, 246);           // #5EF0F6
        private static readonly Color ColBase = C(22, 10, 14);             // #160A0E
        private static readonly Color ColWell = C(28, 12, 17);             // #1C0C11

        // Geometry constants matching MainframeGlass (compact 636px tall so zero dead void)
        private const double WinW = 508;
        private const double WinH = 658;
        private const double SpineX = 12;
        private const double SpineY = 104;
        private const double SpineW = 28;
        private const double PanelX = 46;
        private const double PanelY = 104;
        private const double PanelW = 450;
        private const double PanelH = 542;

        private IntPtr _hwnd = IntPtr.Zero;
        private AppSettings _cfg;
        private int _tabIdx = 0;
        private string _lastTheme;

        // Mutable live theme brushes for smooth HUD color morphing across all 4 cursor packs
        private readonly SolidColorBrush _dynFrost = new SolidColorBrush(ColPanelFrost);
        private readonly SolidColorBrush _dynEdge = new SolidColorBrush(ColEdge);
        private readonly SolidColorBrush _dynSpine = new SolidColorBrush(ColSpine);
        private readonly SolidColorBrush _dynHead = new SolidColorBrush(ColHeadInk);
        private readonly SolidColorBrush _dynTitle = new SolidColorBrush(ColTitleInk);
        private readonly SolidColorBrush _dynCyan = new SolidColorBrush(ColCyan);
        private readonly DropShadowEffect _navSliderGlow = new DropShadowEffect { Color = ColCyan, BlurRadius = 9, ShadowDepth = 0, Opacity = 0.9 };
        private readonly DropShadowEffect _scanBeamGlow = new DropShadowEffect { Color = ColCyan, BlurRadius = 10, ShadowDepth = 0, Opacity = 0.95 };
        private readonly DropShadowEffect _rimGlow = new DropShadowEffect { Color = ColCyan, BlurRadius = 10, ShadowDepth = 0, Opacity = 0.85 };
        private readonly DropShadowEffect _applyGlow = new DropShadowEffect { Color = ColCyan, BlurRadius = 10, ShadowDepth = 0, Opacity = 0.45 };
        private readonly DropShadowEffect _heroBarGlow = new DropShadowEffect { Color = ColCyan, BlurRadius = 6, ShadowDepth = 0, Opacity = 0.7 };
        private readonly DropShadowEffect _themeSelGlow = new DropShadowEffect { Color = ColCyan, BlurRadius = 10, ShadowDepth = 0, Opacity = 0.55 };

        // Dynamic UI references
        private TextBlock _panelTitle;
        private TextBlock _heroTitle;
        private TextBlock _heroBadgeText;
        private Border _heroBadge;
        private Image _heroImg;
        private TextBlock _specTheme;
        private TextBlock _specMotion;
        private Button _quickSwapBtn;
        private ContentControl _tabBody;

        private TextBlock _ctaTitle;
        private TextBlock _ctaDesc;
        private Image _ctaImg;
        private TextBlock _statusText;
        private Canvas _headPanel;
        private Rectangle _headRule;
        private Grid _spineHost;
        private Grid _panelRoot;
        private StackPanel _bootScanWrap;
        private TranslateTransform _bootScanTx;
        private System.Windows.Shapes.Path _bootRimTrace;
        private Border _navSlider;
        private TranslateTransform _navSliderTx;
        private TranslateTransform _themeSelectorTx;
        private TranslateTransform _speedSelectorTx;
        private Border[] _speedCards = new Border[4];
        private TextBlock[] _speedCardLabels = new TextBlock[4];
        private TextBlock[] _speedCardSubs = new TextBlock[4];
        private Border _motionToggleCard;
        private Border _motionTogglePill;
        private TextBlock _motionTogglePillTxt;
        private TranslateTransform _tabSlideTx;
        private StackPanel[] _tabButtons = new StackPanel[4];

        // Module card elements on Home view
        private Border _cardCrimson, _cardBlue, _cardInferno, _cardSky, _cardAnim, _cardSpeed;
        private Border _pillCrimson, _pillBlue, _pillInferno, _pillSky, _pillAnim, _pillSpeed;
        private TextBlock _pillCrimsonTxt, _pillBlueTxt, _pillInfernoTxt, _pillSkyTxt, _pillAnimTxt, _pillSpeedTxt;
        private TextBlock _speedCardVal;
        private Image _animCardImg;

        // Animated WAIT spinner frames
        private List<BitmapSource> _waitFramesCrimson = new List<BitmapSource>();
        private List<BitmapSource> _waitFramesBlue = new List<BitmapSource>();
        private List<BitmapSource> _waitFramesInferno = new List<BitmapSource>();
        private List<BitmapSource> _waitFramesSky = new List<BitmapSource>();
        private List<BitmapSource> _workFramesCrimson = new List<BitmapSource>();
        private List<BitmapSource> _workFramesBlue = new List<BitmapSource>();
        private List<BitmapSource> _workFramesInferno = new List<BitmapSource>();
        private List<BitmapSource> _workFramesSky = new List<BitmapSource>();
        private Image _cursorsBusyImg;
        private Image _cursorsWorkImg;
        private readonly Dictionary<string, Cursor> _cursorObjCache = new Dictionary<string, Cursor>();
        private int _waitIdx = 0;
        private DispatcherTimer _animTimer;

        private readonly Dictionary<string, BitmapSource> _previewCache = new Dictionary<string, BitmapSource>();
        private readonly FontFamily _fontMain = new FontFamily("Bahnschrift, Agency FB, Segoe UI");
        private readonly FontFamily _fontMono = new FontFamily("Cascadia Mono, Consolas");

        public MainFrameWindow()
        {
            _cfg = CursorBackend.LoadSettings();

            Title = "PK GlitchX";
            Width = WinW;
            Height = WinH;
            WindowStyle = WindowStyle.None;
            AllowsTransparency = true;
            Background = Brushes.Transparent;
            ResizeMode = ResizeMode.NoResize;
            ShowInTaskbar = true;
            WindowStartupLocation = WindowStartupLocation.CenterScreen;

            LoadIconAndPreviewAssets();
            BuildRootVisual();

            SourceInitialized += OnSourceInitialized;
            Loaded += (s, e) => PlayBootSequence();
            Closed += OnWindowClosed;
            PreviewKeyDown += OnWindowKeyDown;

            _animTimer = new DispatcherTimer();
            _animTimer.Tick += OnAnimTick;
            UpdateAnimTimer();
        }

        private void LoadIconAndPreviewAssets()
        {
            string icoPath = System.IO.Path.Combine(CursorBackend.ExtIconsDir, "icon128.png");
            if (File.Exists(icoPath))
            {
                try
                {
                    var bi = new BitmapImage();
                    bi.BeginInit();
                    bi.UriSource = new Uri(icoPath, UriKind.Absolute);
                    bi.CacheOption = BitmapCacheOption.OnLoad;
                    bi.EndInit();
                    bi.Freeze();
                    Icon = bi;
                }
                catch { }
            }

            int ms;
            _waitFramesCrimson = CursorBackend.LoadAniPreviewFrames("crimson", "busy.ani", out ms);
            _waitFramesBlue = CursorBackend.LoadAniPreviewFrames("blue", "busy.ani", out ms);
            _waitFramesInferno = CursorBackend.LoadAniPreviewFrames("inferno", "busy.ani", out ms);
            _waitFramesSky = CursorBackend.LoadAniPreviewFrames("sky", "busy.ani", out ms);
            _workFramesCrimson = CursorBackend.LoadAniPreviewFrames("crimson", "working.ani", out ms);
            _workFramesBlue = CursorBackend.LoadAniPreviewFrames("blue", "working.ani", out ms);
            _workFramesInferno = CursorBackend.LoadAniPreviewFrames("inferno", "working.ani", out ms);
            _workFramesSky = CursorBackend.LoadAniPreviewFrames("sky", "working.ani", out ms);
        }

        private BitmapSource GetPreview(string theme, string fname)
        {
            string key = theme + ":" + fname;
            BitmapSource bs;
            if (_previewCache.TryGetValue(key, out bs)) return bs;
            if (theme == "crimson" && fname == "normal.cur")
            {
                string ico128 = System.IO.Path.Combine(CursorBackend.ExtIconsDir, "icon128.png");
                if (File.Exists(ico128))
                {
                    var bi = new BitmapImage();
                    bi.BeginInit();
                    bi.UriSource = new Uri(ico128, UriKind.Absolute);
                    bi.CacheOption = BitmapCacheOption.OnLoad;
                    bi.EndInit();
                    bi.Freeze();
                    _previewCache[key] = bi;
                    return bi;
                }
            }
            bs = CursorBackend.LoadCursorPreview(theme, fname, 32);
            if (bs != null) _previewCache[key] = bs;
            return bs;
        }

        private List<BitmapSource> GetWaitFrames()
        {
            if (_cfg.theme == "blue") return _waitFramesBlue;
            if (_cfg.theme == "inferno") return _waitFramesInferno;
            if (_cfg.theme == "sky") return _waitFramesSky;
            return _waitFramesCrimson;
        }

        private List<BitmapSource> GetWorkFrames()
        {
            if (_cfg.theme == "blue") return _workFramesBlue;
            if (_cfg.theme == "inferno") return _workFramesInferno;
            if (_cfg.theme == "sky") return _workFramesSky;
            return _workFramesCrimson;
        }

        private void OnAnimTick(object sender, EventArgs e)
        {
            if (!_cfg.animations) return;
            var waitFrames = GetWaitFrames();
            var workFrames = GetWorkFrames();
            if (waitFrames.Count > 0)
            {
                _waitIdx = (_waitIdx + 1) % waitFrames.Count;
                if (_animCardImg != null) _animCardImg.Source = waitFrames[_waitIdx];
                if (_cursorsBusyImg != null) _cursorsBusyImg.Source = waitFrames[_waitIdx];
            }
            if (workFrames.Count > 0 && _cursorsWorkImg != null)
            {
                _cursorsWorkImg.Source = workFrames[_waitIdx % workFrames.Count];
            }
        }

        private void UpdateAnimTimer()
        {
            if (_cfg.animations)
            {
                double baseMs = 66.0 / Math.Max(0.25, _cfg.speed);
                _animTimer.Interval = TimeSpan.FromMilliseconds(Math.Max(16, baseMs));
                if (!_animTimer.IsEnabled) _animTimer.Start();
            }
            else
            {
                _animTimer.Stop();
                var waitFrames = GetWaitFrames();
                var workFrames = GetWorkFrames();
                if (_animCardImg != null && waitFrames.Count > 0) _animCardImg.Source = waitFrames[0];
                if (_cursorsBusyImg != null && waitFrames.Count > 0) _cursorsBusyImg.Source = waitFrames[0];
                if (_cursorsWorkImg != null && workFrames.Count > 0) _cursorsWorkImg.Source = workFrames[0];
            }
        }

        private PointCollection BuildPanelPoints(double w, double h)
        {
            double notchY1 = 208;
            double notchY2 = 216;
            return new PointCollection
            {
                new Point(0, 0),
                new Point(w - 22, 0),
                new Point(w, 22),
                new Point(w, notchY1),
                new Point(w - 8, notchY2),
                new Point(w - 8, h - 20),
                new Point(w - 28, h),
                new Point(0, h)
            };
        }

        private Geometry BuildPanelGeometry(double w, double h)
        {
            var pts = BuildPanelPoints(w, h);
            var fig = new PathFigure { StartPoint = pts[0], IsClosed = true, IsFilled = true };
            for (int i = 1; i < pts.Count; i++) fig.Segments.Add(new LineSegment(pts[i], true));
            return new PathGeometry(new[] { fig });
        }

        private Geometry BuildSpineGeometry(double w, double h)
        {
            var fig = new PathFigure { StartPoint = new Point(10, 0), IsClosed = true, IsFilled = true };
            fig.Segments.Add(new LineSegment(new Point(w, 0), true));
            fig.Segments.Add(new LineSegment(new Point(w, h), true));
            fig.Segments.Add(new LineSegment(new Point(0, h), true));
            fig.Segments.Add(new LineSegment(new Point(0, 10), true));
            return new PathGeometry(new[] { fig });
        }

        private DrawingBrush MakeGridBrush()
        {
            var group = new DrawingGroup();
            var bg = new GeometryDrawing(B(ColPanelFrost), null, new RectangleGeometry(new Rect(0, 0, 32, 32)));
            var penGrid = new Pen(B(C(12, 255, 95, 88)), 1.0);
            penGrid.Freeze();
            var vLine = new GeometryDrawing(null, penGrid, new LineGeometry(new Point(0.5, 0), new Point(0.5, 32)));
            var hLine = new GeometryDrawing(null, penGrid, new LineGeometry(new Point(0, 0.5), new Point(32, 0.5)));
            group.Children.Add(vLine);
            group.Children.Add(hLine);

            var db = new DrawingBrush(group)
            {
                TileMode = TileMode.Tile,
                Viewport = new Rect(0, 0, 32, 32),
                ViewportUnits = BrushMappingMode.Absolute
            };
            db.Freeze();
            return db;
        }

        private DrawingBrush MakeScanlineBrush(Color col, double step = 3.0)
        {
            var gd = new GeometryDrawing(B(col), null, new RectangleGeometry(new Rect(0, 0, 1, 1)));
            var db = new DrawingBrush(gd)
            {
                TileMode = TileMode.Tile,
                Viewport = new Rect(0, 0, 4, step),
                ViewportUnits = BrushMappingMode.Absolute
            };
            db.Freeze();
            return db;
        }

        private DrawingBrush MakeHatchBrush(Color col, double step = 7.0)
        {
            var pen = new Pen(B(col), 1.6);
            pen.Freeze();
            var gd = new GeometryDrawing(null, pen, new LineGeometry(new Point(0, step), new Point(step, 0)));
            var db = new DrawingBrush(gd)
            {
                TileMode = TileMode.Tile,
                Viewport = new Rect(0, 0, step, step),
                ViewportUnits = BrushMappingMode.Absolute
            };
            db.Freeze();
            return db;
        }

        private DrawingBrush MakeTickRulerBrush()
        {
            var gd = new GeometryDrawing(B(C(128, 255, 95, 88)), null, new RectangleGeometry(new Rect(0, 0, 1, 4)));
            var db = new DrawingBrush(gd)
            {
                TileMode = TileMode.Tile,
                Viewport = new Rect(0, 0, 24, 4),
                ViewportUnits = BrushMappingMode.Absolute
            };
            db.Freeze();
            return db;
        }

        private void BuildRootVisual()
        {
            var root = new Canvas { Width = WinW, Height = WinH, Background = Brushes.Transparent };

            // 1. OUTER FLOATING TRANSPARENT HEADER (drag handle)
            _headPanel = new Canvas { Width = WinW - 24, Height = 96, Background = Brushes.Transparent, Cursor = Cursors.SizeAll };
            _headPanel.MouseLeftButtonDown += OnDragAreaDown;

            var lblVer = MakeText("1.4.0V", 11, FontWeights.Bold, ColHeadInk, _fontMono);
            lblVer.Foreground = _dynHead;
            Canvas.SetLeft(lblVer, 0);
            Canvas.SetTop(lblVer, 6);
            _headPanel.Children.Add(lblVer);

            var lblBig = MakeText("PK GLITCHX", 38, FontWeights.Bold, ColCapriInk, _fontMain);
            lblBig.Foreground = _dynHead;
            Canvas.SetLeft(lblBig, -2);
            Canvas.SetTop(lblBig, 17);
            _headPanel.Children.Add(lblBig);

            _headRule = new Rectangle { Width = 382, Height = 2, Fill = _dynEdge };
            Canvas.SetLeft(_headRule, 0);
            Canvas.SetTop(_headRule, 63);
            _headPanel.Children.Add(_headRule);

            var tagRect = new Rectangle { Width = 44, Height = 13, Fill = _dynEdge };
            Canvas.SetLeft(tagRect, 0);
            Canvas.SetTop(tagRect, 73);
            _headPanel.Children.Add(tagRect);

            var lblSub = MakeText("MAINFRAME // CURSOR ENGINE", 12, FontWeights.Bold, ColHeadInk, _fontMain);
            lblSub.Foreground = _dynHead;
            Canvas.SetLeft(lblSub, 52);
            Canvas.SetTop(lblSub, 71);
            _headPanel.Children.Add(lblSub);

            Canvas.SetLeft(_headPanel, SpineX);
            Canvas.SetTop(_headPanel, 4);
            root.Children.Add(_headPanel);

            // 2. LEFT RED SPINE (draggable)
            _spineHost = new Grid { Width = SpineW, Height = PanelH, Clip = BuildSpineGeometry(SpineW, PanelH), Cursor = Cursors.SizeAll };
            _spineHost.MouseLeftButtonDown += OnDragAreaDown;
            _spineHost.Children.Add(new System.Windows.Shapes.Path
            {
                Data = BuildSpineGeometry(SpineW, PanelH),
                Fill = _dynSpine
            });
            _spineHost.Children.Add(new Rectangle
            {
                Width = SpineW,
                Height = PanelH,
                Fill = MakeScanlineBrush(C(23, 40, 10, 14), 3.0)
            });
            var midTick = new Rectangle
            {
                Width = 12,
                Height = 2,
                Fill = B(C(58, 20, 24)),
                VerticalAlignment = VerticalAlignment.Top,
                HorizontalAlignment = HorizontalAlignment.Center,
                Margin = new Thickness(0, 250, 0, 0)
            };
            _spineHost.Children.Add(midTick);

            var rotVer = MakeText("1.4.0V", 13, FontWeights.Bold, C(42, 16, 21), _fontMain);
            rotVer.LayoutTransform = new RotateTransform(-90);
            rotVer.VerticalAlignment = VerticalAlignment.Bottom;
            rotVer.HorizontalAlignment = HorizontalAlignment.Center;
            rotVer.Margin = new Thickness(0, 0, 0, 14);
            _spineHost.Children.Add(rotVer);

            Canvas.SetLeft(_spineHost, SpineX);
            Canvas.SetTop(_spineHost, SpineY);
            root.Children.Add(_spineHost);

            // 3. MAIN PANEL (clipped cleanly to CAPRI polygon)
            var panelClip = BuildPanelGeometry(PanelW, PanelH);
            _panelRoot = new Grid { Width = PanelW, Height = PanelH, Clip = panelClip };
            var panelRoot = _panelRoot;

            // Base frosted tint over Acrylic (morphs per cursor theme)
            panelRoot.Children.Add(new System.Windows.Shapes.Path { Data = panelClip, Fill = _dynFrost });

            // Top ambient radial/linear glow
            var topGlow = new LinearGradientBrush(C(60, 110, 22, 34), C(0, 110, 22, 34), new Point(0.5, 0), new Point(0.5, 1));
            topGlow.Freeze();
            panelRoot.Children.Add(new Rectangle { Height = 200, VerticalAlignment = VerticalAlignment.Top, Fill = topGlow, IsHitTestVisible = false });

            // 32px crimson grid + 3px subtle scanlines
            panelRoot.Children.Add(new Rectangle { Fill = MakeGridBrush(), IsHitTestVisible = false });
            panelRoot.Children.Add(new Rectangle { Fill = MakeScanlineBrush(C(6, 255, 255, 255), 3.0), IsHitTestVisible = false });

            // Foreground layout grid inside main panel (left pad 18, right pad 24 to clear notch!)
            var layout = new DockPanel { Margin = new Thickness(18, 12, 24, 12) };

            // Top Title Row (draggable)
            var topBar = new Grid { Height = 36, Background = Brushes.Transparent, Cursor = Cursors.SizeAll };
            topBar.MouseLeftButtonDown += OnDragAreaDown;
            _panelTitle = MakeText("HOME", 22, FontWeights.Bold, ColTitleInk, _fontMain);
            _panelTitle.Foreground = _dynTitle;
            _panelTitle.VerticalAlignment = VerticalAlignment.Center;
            topBar.Children.Add(_panelTitle);

            var topRight = new StackPanel
            {
                Orientation = Orientation.Horizontal,
                HorizontalAlignment = HorizontalAlignment.Right,
                VerticalAlignment = VerticalAlignment.Center
            };
            var countPill = new Border
            {
                BorderBrush = B(C(170, 232, 66, 70)),
                BorderThickness = new Thickness(1),
                Background = B(C(180, 28, 12, 17)),
                Padding = new Thickness(8, 3, 8, 3),
                Margin = new Thickness(0, 0, 10, 0)
            };
            var pillRow = new StackPanel { Orientation = Orientation.Horizontal };
            var diamond = new TextBlock
            {
                Text = "\u25C8 ",
                FontSize = 11,
                Foreground = B(ColCyan),
                FontFamily = _fontMono,
                VerticalAlignment = VerticalAlignment.Center
            };
            diamond.BeginAnimation(UIElement.OpacityProperty, new DoubleAnimation(1.0, 0.35, TimeSpan.FromMilliseconds(950))
            {
                AutoReverse = true,
                RepeatBehavior = RepeatBehavior.Forever
            });
            pillRow.Children.Add(diamond);
            pillRow.Children.Add(MakeText("28 CUR", 11, FontWeights.Bold, ColLightCoral, _fontMono));
            countPill.Child = pillRow;
            topRight.Children.Add(countPill);

            var btnMin = MakeChromeBtn("\u2014", (s, e) => WindowState = WindowState.Minimized);
            var btnClose = MakeChromeBtn("\u2715", (s, e) => Close());
            topRight.Children.Add(btnMin);
            topRight.Children.Add(btnClose);
            topBar.Children.Add(topRight);

            DockPanel.SetDock(topBar, Dock.Top);
            layout.Children.Add(topBar);

            // Hairline rule under title
            var rule1 = new Rectangle { Height = 1, Fill = B(C(191, 232, 66, 70)), Margin = new Thickness(0, 6, 0, 0) };
            DockPanel.SetDock(rule1, Dock.Top);
            layout.Children.Add(rule1);

            // Nav Tabs Row ([Q] [HOME] [CURSORS] [MOTION] [SYSTEM] [E])
            var navGrid = new Grid { Height = 50, Margin = new Thickness(0, 2, 0, 0) };
            navGrid.ColumnDefinitions.Add(new ColumnDefinition { Width = new GridLength(30) });
            navGrid.ColumnDefinitions.Add(new ColumnDefinition { Width = new GridLength(1, GridUnitType.Star) });
            navGrid.ColumnDefinitions.Add(new ColumnDefinition { Width = new GridLength(1, GridUnitType.Star) });
            navGrid.ColumnDefinitions.Add(new ColumnDefinition { Width = new GridLength(1, GridUnitType.Star) });
            navGrid.ColumnDefinitions.Add(new ColumnDefinition { Width = new GridLength(1, GridUnitType.Star) });
            navGrid.ColumnDefinitions.Add(new ColumnDefinition { Width = new GridLength(30) });

            var keyQ = MakeKeyCap("Q", (s, e) => SwitchTab((_tabIdx + 3) % 4));
            Grid.SetColumn(keyQ, 0);
            navGrid.Children.Add(keyQ);

            var keyE = MakeKeyCap("E", (s, e) => SwitchTab((_tabIdx + 1) % 4));
            Grid.SetColumn(keyE, 5);
            navGrid.Children.Add(keyE);

            string[] tabLabels = { "HOME", "CURSORS", "MOTION", "SYSTEM" };
            string[] tabGlyphs = { "\u25A6", "\u27A4", "\u25CE", "\u2630" };
            for (int i = 0; i < 4; i++)
            {
                int idx = i;
                var cell = new Grid { Background = Brushes.Transparent, Cursor = Cursors.Hand, Tag = "clickable" };
                var sp = new StackPanel { VerticalAlignment = VerticalAlignment.Center, HorizontalAlignment = HorizontalAlignment.Center };
                cell.MouseLeftButtonUp += (s, e) => SwitchTab(idx);
                AttachCyberHover(sp, 1.06, -1.5);
                cell.MouseEnter += (s, e) =>
                {
                    if (_tabIdx != idx)
                    {
                        foreach (UIElement el in sp.Children)
                        {
                            var tb = el as TextBlock;
                            if (tb != null) tb.Foreground = B(ColWhite);
                        }
                    }
                };
                cell.MouseLeave += (s, e) =>
                {
                    if (_tabIdx != idx)
                    {
                        foreach (UIElement el in sp.Children)
                        {
                            var tb = el as TextBlock;
                            if (tb != null) tb.Foreground = B(ColTitleInk);
                        }
                    }
                };

                var glyph = MakeText(tabGlyphs[i], 14, FontWeights.Bold, i == 0 ? ColCyan : ColTitleInk, _fontMain);
                glyph.HorizontalAlignment = HorizontalAlignment.Center;
                var lbl = MakeText(tabLabels[i], 10.5, FontWeights.Bold, i == 0 ? ColCyan : ColTitleInk, _fontMain);
                lbl.HorizontalAlignment = HorizontalAlignment.Center;
                lbl.Margin = new Thickness(0, 2, 0, 0);
                sp.Children.Add(glyph);
                sp.Children.Add(lbl);
                _tabButtons[i] = sp;
                cell.Children.Add(sp);

                Grid.SetColumn(cell, i + 1);
                navGrid.Children.Add(cell);
            }

            // Sliding glowing cyan indicator bar across the 4 tab columns
            var navOverlay = new Canvas { IsHitTestVisible = false, VerticalAlignment = VerticalAlignment.Bottom, Height = 3 };
            Grid.SetColumnSpan(navOverlay, 6);
            _navSliderTx = new TranslateTransform(30 + 17.5, 0);
            _navSlider = new Border
            {
                Height = 2.5,
                Width = 52,
                Background = _dynCyan,
                RenderTransform = _navSliderTx,
                Effect = _navSliderGlow
            };
            navOverlay.Children.Add(_navSlider);
            navGrid.Children.Add(navOverlay);

            DockPanel.SetDock(navGrid, Dock.Top);
            layout.Children.Add(navGrid);

            // Tick ruler + hairline
            var rulerWrap = new StackPanel { Margin = new Thickness(0, 0, 0, 8) };
            rulerWrap.Children.Add(new Rectangle { Height = 4, Fill = MakeTickRulerBrush() });
            rulerWrap.Children.Add(new Rectangle { Height = 1, Fill = B(C(115, 255, 95, 88)) });
            DockPanel.SetDock(rulerWrap, Dock.Top);
            layout.Children.Add(rulerWrap);

            // Bottom Docked CTA Banner + Footer Links + Status Strip
            var bottomDock = BuildBottomDock();
            DockPanel.SetDock(bottomDock, Dock.Bottom);
            layout.Children.Add(bottomDock);

            // Center Tab Content
            _tabSlideTx = new TranslateTransform(0, 0);
            _tabBody = new ContentControl { RenderTransform = _tabSlideTx };
            layout.Children.Add(_tabBody);

            panelRoot.Children.Add(layout);
            panelRoot.MouseLeftButtonDown += OnPanelBackgroundDown;

            // Sharp chamfered 1.5px border + boot scanline & perimeter trace
            panelRoot.Children.Add(new System.Windows.Shapes.Path
            {
                Data = panelClip,
                Stroke = _dynEdge,
                StrokeThickness = 1.5,
                IsHitTestVisible = false
            });

            _bootScanTx = new TranslateTransform(0, -40);
            _bootScanWrap = new StackPanel
            {
                VerticalAlignment = VerticalAlignment.Top,
                HorizontalAlignment = HorizontalAlignment.Stretch,
                IsHitTestVisible = false,
                Opacity = 0.0,
                RenderTransform = _bootScanTx
            };
            var trailBrush = new LinearGradientBrush(C(0, 94, 240, 246), C(70, 94, 240, 246), new Point(0.5, 0), new Point(0.5, 1));
            trailBrush.Freeze();
            _bootScanWrap.Children.Add(new Rectangle { Height = 26, Fill = trailBrush });
            _bootScanWrap.Children.Add(new Rectangle
            {
                Height = 2,
                Fill = _dynCyan,
                Effect = _scanBeamGlow
            });
            panelRoot.Children.Add(_bootScanWrap);

            _bootRimTrace = new System.Windows.Shapes.Path
            {
                Data = panelClip,
                Stroke = _dynCyan,
                StrokeThickness = 2.0,
                StrokeDashArray = new DoubleCollection { 40, 240 },
                StrokeDashOffset = 0,
                Opacity = 0.0,
                IsHitTestVisible = false,
                Effect = _rimGlow
            };
            panelRoot.Children.Add(_bootRimTrace);

            Canvas.SetLeft(panelRoot, PanelX);
            Canvas.SetTop(panelRoot, PanelY);
            root.Children.Add(panelRoot);

            Content = root;
            SwitchTab(0, false);
            RefreshUiState("READY");
        }

        private StackPanel BuildBottomDock()
        {
            var stack = new StackPanel { Margin = new Thickness(0, 8, 0, 0) };

            // Chamfered Action CTA Bar
            var ctaCard = new Border
            {
                BorderBrush = B(C(140, 232, 66, 70)),
                BorderThickness = new Thickness(1),
                Background = MakeCardGradientBrush(false),
                Padding = new Thickness(10, 8, 10, 8)
            };
            var ctaGrid = new Grid();
            ctaGrid.ColumnDefinitions.Add(new ColumnDefinition { Width = new GridLength(36) });
            ctaGrid.ColumnDefinitions.Add(new ColumnDefinition { Width = new GridLength(1, GridUnitType.Star) });
            ctaGrid.ColumnDefinitions.Add(new ColumnDefinition { Width = GridLength.Auto });

            var icoBox = new Border
            {
                Width = 30,
                Height = 30,
                BorderBrush = B(C(160, 232, 66, 70)),
                BorderThickness = new Thickness(1),
                Background = B(ColWell)
            };
            _ctaImg = new Image { Width = 22, Height = 22, Stretch = Stretch.Uniform };
            icoBox.Child = _ctaImg;
            Grid.SetColumn(icoBox, 0);
            ctaGrid.Children.Add(icoBox);

            var mid = new StackPanel { Margin = new Thickness(8, 0, 8, 0), VerticalAlignment = VerticalAlignment.Center };
            _ctaTitle = MakeText("CRIMSON PACK", 11.5, FontWeights.Bold, ColWhite, _fontMain);
            _ctaDesc = MakeText("Apply #FF5F58 glitch cursors across Windows 11.", 9.5, FontWeights.Normal, ColDim, _fontMain);
            mid.Children.Add(_ctaTitle);
            mid.Children.Add(_ctaDesc);
            Grid.SetColumn(mid, 1);
            ctaGrid.Children.Add(mid);

            var applyBtn = new Button
            {
                Content = MakeApplyButtonContent(),
                Background = _dynCyan,
                Foreground = B(ColBase),
                BorderThickness = new Thickness(0),
                Padding = new Thickness(12, 7, 12, 7),
                Cursor = Cursors.Hand,
                Effect = _applyGlow
            };
            applyBtn.Click += (s, e) => { PulseElement(applyBtn); DoApply(); };
            AttachCyberHover(applyBtn, 1.04, -1.5);
            Grid.SetColumn(applyBtn, 2);
            ctaGrid.Children.Add(applyBtn);

            ctaCard.Child = ctaGrid;
            stack.Children.Add(ctaCard);

            // Control strip: PK GLITCHX  [HIDE]  [RESTORE]  [QUIT]
            var ctrlBar = new DockPanel { Margin = new Thickness(0, 8, 0, 4) };
            var lblLeft = MakeText("PK GLITCHX", 11.5, FontWeights.Bold, ColEdge, _fontMain);
            lblLeft.Foreground = _dynEdge;
            lblLeft.VerticalAlignment = VerticalAlignment.Center;
            DockPanel.SetDock(lblLeft, Dock.Left);
            ctrlBar.Children.Add(lblLeft);

            var btns = new StackPanel { Orientation = Orientation.Horizontal, HorizontalAlignment = HorizontalAlignment.Right };
            btns.Children.Add(MakeFooterBtn("HIDE", (s, e) => WindowState = WindowState.Minimized));
            btns.Children.Add(MakeFooterBtn("RESTORE", (s, e) => DoRestore()));
            btns.Children.Add(MakeFooterBtn("QUIT", (s, e) => Close()));
            ctrlBar.Children.Add(btns);
            stack.Children.Add(ctrlBar);

            // Bottom status line
            var footRow = new DockPanel();
            var verL = MakeText("v1.4 // Windows + Web", 10, FontWeights.Normal, ColFaint, _fontMono);
            DockPanel.SetDock(verL, Dock.Left);
            footRow.Children.Add(verL);
            _statusText = MakeText("APPLIED_CRIMSON", 10, FontWeights.Bold, ColCyan, _fontMono);
            _statusText.Foreground = _dynCyan;
            _statusText.HorizontalAlignment = HorizontalAlignment.Right;
            footRow.Children.Add(_statusText);
            stack.Children.Add(footRow);

            return stack;
        }

        private StackPanel MakeApplyButtonContent()
        {
            var sp = new StackPanel { Orientation = Orientation.Horizontal };
            sp.Children.Add(MakeText("APPLY ", 11.5, FontWeights.Bold, ColBase, _fontMain));
            var fBox = new Border
            {
                BorderBrush = B(ColBase),
                BorderThickness = new Thickness(1),
                Padding = new Thickness(4, 0, 4, 0),
                Margin = new Thickness(2, 0, 0, 0)
            };
            fBox.Child = MakeText("F", 10, FontWeights.Bold, ColBase, _fontMono);
            sp.Children.Add(fBox);
            return sp;
        }

        private UIElement BuildHomeTab()
        {
            var sp = new StackPanel();

            // HERO PROFILE CARD
            var heroCard = new Border
            {
                BorderBrush = B(C(150, 232, 66, 70)),
                BorderThickness = new Thickness(1),
                Background = MakeCardGradientBrush(false),
                Padding = new Thickness(10)
            };
            var heroGrid = new Grid();
            heroGrid.RowDefinitions.Add(new RowDefinition { Height = GridLength.Auto });
            heroGrid.RowDefinitions.Add(new RowDefinition { Height = GridLength.Auto });

            var top = new Grid();
            top.ColumnDefinitions.Add(new ColumnDefinition { Width = new GridLength(76) });
            top.ColumnDefinitions.Add(new ColumnDefinition { Width = new GridLength(1, GridUnitType.Star) });

            // Left Framed Avatar Box + Red Bottom Tag
            var avatarFrame = new Border
            {
                Width = 68,
                Height = 76,
                BorderBrush = B(ColEdge),
                BorderThickness = new Thickness(1.2),
                Background = B(ColBase),
                HorizontalAlignment = HorizontalAlignment.Left
            };
            var avStack = new DockPanel();
            var avFooter = new Border { Background = B(ColEdge), Height = 16 };
            avFooter.Child = MakeText("PK GLITCHX", 9, FontWeights.Bold, ColBase, _fontMono, HorizontalAlignment.Center);
            DockPanel.SetDock(avFooter, Dock.Bottom);
            avStack.Children.Add(avFooter);
            _heroImg = new Image { Width = 50, Height = 50, Stretch = Stretch.Uniform };
            RenderOptions.SetBitmapScalingMode(_heroImg, BitmapScalingMode.HighQuality);
            var heroFloatTx = new TranslateTransform(0, 0);
            _heroImg.RenderTransform = heroFloatTx;
            heroFloatTx.BeginAnimation(TranslateTransform.YProperty, new DoubleAnimation(-2.5, 2.5, TimeSpan.FromMilliseconds(1400))
            {
                AutoReverse = true,
                RepeatBehavior = RepeatBehavior.Forever,
                EasingFunction = new SineEase { EasingMode = EasingMode.EaseInOut }
            });
            avStack.Children.Add(_heroImg);
            avatarFrame.Child = avStack;
            Grid.SetColumn(avatarFrame, 0);
            top.Children.Add(avatarFrame);

            // Right Telemetry Column
            var info = new StackPanel { Margin = new Thickness(10, 0, 0, 0) };
            var infoHead = new DockPanel();
            _heroTitle = MakeText("PK GLITCHX", 15, FontWeights.Bold, ColInk, _fontMain);
            DockPanel.SetDock(_heroTitle, Dock.Left);
            infoHead.Children.Add(_heroTitle);

            _heroBadge = new Border
            {
                BorderBrush = B(ColCyan),
                BorderThickness = new Thickness(1),
                Background = B(C(120, 12, 42, 46)),
                Padding = new Thickness(8, 2, 8, 2),
                HorizontalAlignment = HorizontalAlignment.Right
            };
            _heroBadgeText = MakeText("\u25C8 ACTIVE", 10, FontWeights.Bold, ColCyan, _fontMono);
            _heroBadge.Child = _heroBadgeText;
            infoHead.Children.Add(_heroBadge);
            info.Children.Add(infoHead);

            // Glowing Cyan Bar (subtle ambient pulse)
            var heroBar = new Rectangle
            {
                Height = 2,
                Fill = _dynCyan,
                Margin = new Thickness(0, 5, 0, 7),
                Effect = _heroBarGlow
            };
            heroBar.BeginAnimation(UIElement.OpacityProperty, new DoubleAnimation(0.55, 1.0, TimeSpan.FromMilliseconds(1100))
            {
                AutoReverse = true,
                RepeatBehavior = RepeatBehavior.Forever
            });
            info.Children.Add(heroBar);

            // 2x2 Telemetry Specs
            var specGrid = new Grid();
            specGrid.ColumnDefinitions.Add(new ColumnDefinition { Width = new GridLength(1, GridUnitType.Star) });
            specGrid.ColumnDefinitions.Add(new ColumnDefinition { Width = new GridLength(1, GridUnitType.Star) });
            specGrid.RowDefinitions.Add(new RowDefinition { Height = GridLength.Auto });
            specGrid.RowDefinitions.Add(new RowDefinition { Height = GridLength.Auto });

            _specTheme = AddSpec(specGrid, 0, 0, "THEME", "CRIMSON");
            AddSpec(specGrid, 0, 1, "SLOTS", "17 / 17 WIN");
            _specMotion = AddSpec(specGrid, 1, 0, "MOTION", "FULL 1.0X");
            AddSpec(specGrid, 1, 1, "PACK", "32X32 + ANI");
            info.Children.Add(specGrid);

            Grid.SetColumn(info, 1);
            top.Children.Add(info);
            Grid.SetRow(top, 0);
            heroGrid.Children.Add(top);

            // Hero Bottom Quick Swap Bar
            var swapBar = new DockPanel { Margin = new Thickness(0, 8, 0, 0) };
            var lblSwap = MakeText("QUICK SWAP THEME:", 10, FontWeights.Bold, ColDim, _fontMono);
            lblSwap.VerticalAlignment = VerticalAlignment.Center;
            DockPanel.SetDock(lblSwap, Dock.Left);
            swapBar.Children.Add(lblSwap);

            _quickSwapBtn = new Button
            {
                Content = "CYCLE ALL 4 THEMES  \u25B6",
                FontFamily = _fontMain,
                FontSize = 11.5,
                FontWeight = FontWeights.Bold,
                Foreground = B(ColWhite),
                Background = B(ColWell),
                BorderBrush = B(ColEdge),
                BorderThickness = new Thickness(1),
                Padding = new Thickness(12, 4, 12, 4),
                HorizontalAlignment = HorizontalAlignment.Right,
                Cursor = Cursors.Hand
            };
            _quickSwapBtn.Click += (s, e) =>
            {
                if (_cfg.theme == "crimson") _cfg.theme = "blue";
                else if (_cfg.theme == "blue") _cfg.theme = "inferno";
                else if (_cfg.theme == "inferno") _cfg.theme = "sky";
                else _cfg.theme = "crimson";
                PulseElement(_quickSwapBtn);
                TriggerScanFlash(0, 320);
                RefreshUiState("THEME_READY");
            };
            AttachCyberHover(_quickSwapBtn, 1.03, -1.0);
            swapBar.Children.Add(_quickSwapBtn);
            Grid.SetRow(swapBar, 1);
            heroGrid.Children.Add(swapBar);

            heroCard.Child = heroGrid;
            sp.Children.Add(heroCard);

            // THEMES [4] Header Row
            var modHead = new DockPanel { Margin = new Thickness(0, 8, 0, 5) };
            var mhLeft = new StackPanel { Orientation = Orientation.Horizontal };
            mhLeft.Children.Add(MakeText("THEMES ", 13, FontWeights.Bold, ColTitleInk, _fontMain));
            mhLeft.Children.Add(MakeText("[4]", 13, FontWeights.Bold, ColCyan, _fontMono));
            DockPanel.SetDock(mhLeft, Dock.Left);
            modHead.Children.Add(mhLeft);
            var mhRight = MakeText("CLICK TO SELECT PACK", 10, FontWeights.Normal, ColFaint, _fontMono);
            mhRight.HorizontalAlignment = HorizontalAlignment.Right;
            mhRight.VerticalAlignment = VerticalAlignment.Center;
            modHead.Children.Add(mhRight);
            sp.Children.Add(modHead);

            // 4 Theme Cards Row with sliding glowing selector overlay
            var cardsHost = new Grid();
            var cards = new Grid();
            for (int c = 0; c < 4; c++) cards.ColumnDefinitions.Add(new ColumnDefinition { Width = new GridLength(1, GridUnitType.Star) });

            _cardCrimson = BuildModuleCard("THEME", "CRIMSON", GetPreview("crimson", "normal.cur"),
                out _pillCrimson, out _pillCrimsonTxt, (s, e) => { _cfg.theme = "crimson"; AnimateThemeSelector(0); RefreshUiState("CRIMSON_SELECTED"); }, 92);
            Grid.SetColumn(_cardCrimson, 0);
            _cardCrimson.Margin = new Thickness(0, 0, 6, 0);
            cards.Children.Add(_cardCrimson);

            _cardBlue = BuildModuleCard("THEME", "BLUE", GetPreview("blue", "normal.cur"),
                out _pillBlue, out _pillBlueTxt, (s, e) => { _cfg.theme = "blue"; AnimateThemeSelector(1); RefreshUiState("BLUE_SELECTED"); }, 92);
            Grid.SetColumn(_cardBlue, 1);
            _cardBlue.Margin = new Thickness(0, 0, 6, 0);
            cards.Children.Add(_cardBlue);

            _cardInferno = BuildModuleCard("THEME", "INFERNO", GetPreview("inferno", "normal.cur"),
                out _pillInferno, out _pillInfernoTxt, (s, e) => { _cfg.theme = "inferno"; AnimateThemeSelector(2); RefreshUiState("INFERNO_SELECTED"); }, 92);
            Grid.SetColumn(_cardInferno, 2);
            _cardInferno.Margin = new Thickness(0, 0, 6, 0);
            cards.Children.Add(_cardInferno);

            _cardSky = BuildModuleCard("THEME", "SKYFALL", GetPreview("sky", "normal.cur"),
                out _pillSky, out _pillSkyTxt, (s, e) => { _cfg.theme = "sky"; AnimateThemeSelector(3); RefreshUiState("SKYFALL_SELECTED"); }, 92);
            Grid.SetColumn(_cardSky, 3);
            cards.Children.Add(_cardSky);
            cardsHost.Children.Add(cards);

            var themeSelOverlay = new Canvas { IsHitTestVisible = false, Height = 92 };
            int initThemeIdx = _cfg.theme == "blue" ? 1 : (_cfg.theme == "inferno" ? 2 : (_cfg.theme == "sky" ? 3 : 0));
            _themeSelectorTx = new TranslateTransform(initThemeIdx * 103.5, 0);
            themeSelOverlay.Children.Add(new Border
            {
                Width = 97.5,
                Height = 92,
                BorderBrush = _dynCyan,
                BorderThickness = new Thickness(1.6),
                Background = B(C(14, 94, 240, 246)),
                RenderTransform = _themeSelectorTx,
                Effect = _themeSelGlow
            });
            cardsHost.Children.Add(themeSelOverlay);
            sp.Children.Add(cardsHost);

            // Compact Motion Controls Bar (Animation Toggle + Speed Cycle)
            var motionRow = new Grid { Margin = new Thickness(0, 6, 0, 0) };
            motionRow.ColumnDefinitions.Add(new ColumnDefinition { Width = new GridLength(1, GridUnitType.Star) });
            motionRow.ColumnDefinitions.Add(new ColumnDefinition { Width = new GridLength(1, GridUnitType.Star) });

            _cardAnim = BuildCompactControlCard("LOOP", "ANIM", GetPreview(_cfg.theme, "busy.ani"),
                out _pillAnim, out _pillAnimTxt, (s, e) =>
                {
                    _cfg.animations = !_cfg.animations;
                    UpdateAnimTimer();
                    RefreshUiState(_cfg.animations ? "ANIM_ON" : "ANIM_OFF");
                }, out _animCardImg);
            Grid.SetColumn(_cardAnim, 0);
            _cardAnim.Margin = new Thickness(0, 0, 6, 0);
            motionRow.Children.Add(_cardAnim);

            _cardSpeed = BuildCompactSpeedCard(out _pillSpeed, out _pillSpeedTxt, out _speedCardVal, (s, e) =>
            {
                double[] steps = { 0.5, 1.0, 1.5, 2.0 };
                int idx = Array.IndexOf(steps, _cfg.speed);
                _cfg.speed = steps[(idx + 1 + steps.Length) % steps.Length];
                UpdateAnimTimer();
                RefreshUiState(string.Format("SPEED_{0:0.0}X", _cfg.speed));
            });
            Grid.SetColumn(_cardSpeed, 1);
            motionRow.Children.Add(_cardSpeed);

            sp.Children.Add(motionRow);
            StaggerChildren(new UIElement[] { heroCard, modHead, cardsHost, motionRow }, 32);
            return sp;
        }

        private Cursor TryLoadHoverCursor(string theme, string fileName)
        {
            string key = theme + ":" + fileName;
            Cursor cached;
            if (_cursorObjCache.TryGetValue(key, out cached)) return cached;
            string full = System.IO.Path.Combine(CursorBackend.GetPackDir(theme), fileName);
            Cursor result = Cursors.Hand;
            if (File.Exists(full))
            {
                try
                {
                    result = new Cursor(full);
                }
                catch { result = Cursors.Hand; }
            }
            _cursorObjCache[key] = result;
            return result;
        }

        private UIElement BuildCursorsTab()
        {
            _cursorsBusyImg = null;
            _cursorsWorkImg = null;
            var outer = new StackPanel();

            var hdr = new DockPanel();
            var hLeft = new StackPanel { Orientation = Orientation.Horizontal };
            hLeft.Children.Add(MakeText("ALL PACK CURSORS  ", 12, FontWeights.Bold, ColTitleInk, _fontMain));
            hLeft.Children.Add(MakeText("[" + _cfg.theme.ToUpperInvariant() + "]", 11.5, FontWeights.Bold, ColCyan, _fontMono));
            DockPanel.SetDock(hLeft, Dock.Left);
            hdr.Children.Add(hLeft);

            var hHint = MakeText("HOVER TO TEST LIVE", 9.5, FontWeights.Bold, ColDim, _fontMono);
            hHint.HorizontalAlignment = HorizontalAlignment.Right;
            hHint.VerticalAlignment = VerticalAlignment.Center;
            hdr.Children.Add(hHint);
            outer.Children.Add(hdr);

            var grid = new System.Windows.Controls.Primitives.UniformGrid { Columns = 4, Margin = new Thickness(0, 7, 0, 0) };
            Tuple<string, string>[] showcase =
            {
                Tuple.Create("ARROW", "normal.cur"),
                Tuple.Create("LINK", "link.cur"),
                Tuple.Create("BUSY", "busy.ani"),
                Tuple.Create("WORK", "working.ani"),
                Tuple.Create("TEXT", "text.cur"),
                Tuple.Create("CROSS", "precision.cur"),
                Tuple.Create("MOVE", "move.cur"),
                Tuple.Create("GRAB", "grab.cur"),
                Tuple.Create("GRAB+", "grabbing.cur"),
                Tuple.Create("ZOOM+", "zoom-in.cur"),
                Tuple.Create("ZOOM-", "zoom-out.cur"),
                Tuple.Create("RESIZE", "resize_nwse.cur"),
            };

            for (int i = 0; i < showcase.Length; i++)
            {
                var item = showcase[i];
                int idx = i;
                var tileScale = new ScaleTransform(1.0, 1.0);
                var tile = new Border
                {
                    BorderBrush = B(C(125, 232, 66, 70)),
                    BorderThickness = new Thickness(1),
                    Background = MakeCardGradientBrush(false),
                    Margin = new Thickness(0, 0, (i % 4 == 3) ? 0 : 6, 6),
                    Height = 82,
                    RenderTransformOrigin = new Point(0.5, 0.5),
                    RenderTransform = tileScale,
                    Cursor = TryLoadHoverCursor(_cfg.theme, item.Item2),
                    Tag = "clickable"
                };

                var tileGrid = new Grid();
                tileGrid.Children.Add(new Rectangle { Fill = MakeHatchBrush(C(18, 255, 95, 88), 7.0), IsHitTestVisible = false });

                var cornerDot = new Rectangle
                {
                    Width = 4,
                    Height = 4,
                    Fill = B(C(140, 232, 66, 70)),
                    HorizontalAlignment = HorizontalAlignment.Right,
                    VerticalAlignment = VerticalAlignment.Top,
                    Margin = new Thickness(0, 4, 4, 0)
                };
                tileGrid.Children.Add(cornerDot);

                var st = new StackPanel { HorizontalAlignment = HorizontalAlignment.Center, VerticalAlignment = VerticalAlignment.Center };
                var imgTx = new TranslateTransform(0, 0);
                var img = new Image
                {
                    Width = 30,
                    Height = 30,
                    Source = GetPreview(_cfg.theme, item.Item2),
                    Stretch = Stretch.Uniform,
                    RenderTransform = imgTx
                };
                RenderOptions.SetBitmapScalingMode(img, BitmapScalingMode.NearestNeighbor);
                if (item.Item2 == "busy.ani") _cursorsBusyImg = img;
                else if (item.Item2 == "working.ani") _cursorsWorkImg = img;
                st.Children.Add(img);

                var lbl = MakeText(item.Item1, 9.5, FontWeights.Bold, ColLightCoral, _fontMono, HorizontalAlignment.Center);
                lbl.Margin = new Thickness(0, 4, 0, 0);
                st.Children.Add(lbl);

                var subFile = MakeText(item.Item2.Replace(".cur", "").Replace(".ani", ""), 8, FontWeights.Normal, ColFaint, _fontMono, HorizontalAlignment.Center);
                st.Children.Add(subFile);

                tileGrid.Children.Add(st);
                tile.Child = tileGrid;

                tile.MouseEnter += (s, e) =>
                {
                    tile.BorderBrush = B(ColCyan);
                    tile.Background = MakeCardGradientBrush(true);
                    cornerDot.Fill = B(ColCyan);
                    lbl.Foreground = B(ColCyan);
                    tile.Effect = new DropShadowEffect { Color = ColCyan, BlurRadius = 10, ShadowDepth = 0, Opacity = 0.45 };
                    var ease = new CubicEase { EasingMode = EasingMode.EaseOut };
                    tileScale.BeginAnimation(ScaleTransform.ScaleXProperty, new DoubleAnimation(1.04, TimeSpan.FromMilliseconds(130)) { EasingFunction = ease });
                    tileScale.BeginAnimation(ScaleTransform.ScaleYProperty, new DoubleAnimation(1.04, TimeSpan.FromMilliseconds(130)) { EasingFunction = ease });
                    imgTx.BeginAnimation(TranslateTransform.YProperty, new DoubleAnimation(-3, TimeSpan.FromMilliseconds(130)) { EasingFunction = ease });
                    if (_statusText != null) _statusText.Text = "LIVE_HOVER // " + item.Item2.ToUpperInvariant();
                };
                tile.MouseLeave += (s, e) =>
                {
                    tile.BorderBrush = B(C(125, 232, 66, 70));
                    tile.Background = MakeCardGradientBrush(false);
                    cornerDot.Fill = B(C(140, 232, 66, 70));
                    lbl.Foreground = B(ColLightCoral);
                    tile.Effect = null;
                    var ease = new CubicEase { EasingMode = EasingMode.EaseOut };
                    tileScale.BeginAnimation(ScaleTransform.ScaleXProperty, new DoubleAnimation(1.0, TimeSpan.FromMilliseconds(150)) { EasingFunction = ease });
                    tileScale.BeginAnimation(ScaleTransform.ScaleYProperty, new DoubleAnimation(1.0, TimeSpan.FromMilliseconds(150)) { EasingFunction = ease });
                    imgTx.BeginAnimation(TranslateTransform.YProperty, new DoubleAnimation(0, TimeSpan.FromMilliseconds(150)) { EasingFunction = ease });
                };
                tile.MouseLeftButtonUp += (s, e) =>
                {
                    var bounce = new DoubleAnimationUsingKeyFrames { Duration = TimeSpan.FromMilliseconds(180) };
                    bounce.KeyFrames.Add(new EasingDoubleKeyFrame(0.94, KeyTime.FromPercent(0.0)));
                    bounce.KeyFrames.Add(new EasingDoubleKeyFrame(1.06, KeyTime.FromPercent(0.5)));
                    bounce.KeyFrames.Add(new EasingDoubleKeyFrame(1.04, KeyTime.FromPercent(1.0)));
                    tileScale.BeginAnimation(ScaleTransform.ScaleXProperty, bounce);
                    tileScale.BeginAnimation(ScaleTransform.ScaleYProperty, bounce);
                    if (_statusText != null) _statusText.Text = "INSPECT // " + item.Item2.ToUpperInvariant();
                };

                // Staggered entrance fade-in
                tile.Opacity = 0.0;
                var fade = new DoubleAnimation(0.0, 1.0, TimeSpan.FromMilliseconds(200))
                {
                    BeginTime = TimeSpan.FromMilliseconds(idx * 18),
                    EasingFunction = new CubicEase { EasingMode = EasingMode.EaseOut }
                };
                tile.BeginAnimation(UIElement.OpacityProperty, fade);

                grid.Children.Add(tile);
            }
            outer.Children.Add(grid);
            return outer;
        }

        private void AnimateThemeSelector(int idx)
        {
            if (_themeSelectorTx == null) return;
            var anim = new DoubleAnimation(idx * 103.5, TimeSpan.FromMilliseconds(210))
            {
                EasingFunction = new CubicEase { EasingMode = EasingMode.EaseOut }
            };
            _themeSelectorTx.BeginAnimation(TranslateTransform.XProperty, anim);
        }

        private void AnimateSpeedSelector(int idx)
        {
            if (_speedSelectorTx != null)
            {
                var anim = new DoubleAnimation(idx * 103.5, TimeSpan.FromMilliseconds(210))
                {
                    EasingFunction = new CubicEase { EasingMode = EasingMode.EaseOut }
                };
                _speedSelectorTx.BeginAnimation(TranslateTransform.XProperty, anim);
            }
            for (int i = 0; i < 4; i++)
            {
                bool sel = (i == idx);
                if (_speedCardLabels[i] != null) _speedCardLabels[i].Foreground = B(sel ? ColCyan : ColWhite);
                if (_speedCardSubs[i] != null)
                {
                    _speedCardSubs[i].Text = sel ? "SELECTED" : "SET";
                    _speedCardSubs[i].Foreground = B(sel ? ColCyan : ColFaint);
                }
                if (_speedCards[i] != null)
                {
                    _speedCards[i].Background = MakeCardGradientBrush(sel);
                    if (sel) PulseElement(_speedCards[i]);
                }
            }
        }

        private static void AttachCyberHover(FrameworkElement el, double scaleHover = 1.03, double liftY = -1.5)
        {
            var tg = new TransformGroup();
            var sc = new ScaleTransform(1.0, 1.0);
            var tx = new TranslateTransform(0.0, 0.0);
            tg.Children.Add(sc);
            tg.Children.Add(tx);
            el.RenderTransformOrigin = new Point(0.5, 0.5);
            el.RenderTransform = tg;

            var ease = new CubicEase { EasingMode = EasingMode.EaseOut };
            el.MouseEnter += (s, e) =>
            {
                sc.BeginAnimation(ScaleTransform.ScaleXProperty, new DoubleAnimation(scaleHover, TimeSpan.FromMilliseconds(130)) { EasingFunction = ease });
                sc.BeginAnimation(ScaleTransform.ScaleYProperty, new DoubleAnimation(scaleHover, TimeSpan.FromMilliseconds(130)) { EasingFunction = ease });
                tx.BeginAnimation(TranslateTransform.YProperty, new DoubleAnimation(liftY, TimeSpan.FromMilliseconds(130)) { EasingFunction = ease });
            };
            el.MouseLeave += (s, e) =>
            {
                sc.BeginAnimation(ScaleTransform.ScaleXProperty, new DoubleAnimation(1.0, TimeSpan.FromMilliseconds(150)) { EasingFunction = ease });
                sc.BeginAnimation(ScaleTransform.ScaleYProperty, new DoubleAnimation(1.0, TimeSpan.FromMilliseconds(150)) { EasingFunction = ease });
                tx.BeginAnimation(TranslateTransform.YProperty, new DoubleAnimation(0.0, TimeSpan.FromMilliseconds(150)) { EasingFunction = ease });
            };
            el.MouseLeftButtonDown += (s, e) =>
            {
                sc.BeginAnimation(ScaleTransform.ScaleXProperty, new DoubleAnimation(0.95, TimeSpan.FromMilliseconds(75)));
                sc.BeginAnimation(ScaleTransform.ScaleYProperty, new DoubleAnimation(0.95, TimeSpan.FromMilliseconds(75)));
            };
            el.MouseLeftButtonUp += (s, e) =>
            {
                sc.BeginAnimation(ScaleTransform.ScaleXProperty, new DoubleAnimation(scaleHover, TimeSpan.FromMilliseconds(120)) { EasingFunction = ease });
                sc.BeginAnimation(ScaleTransform.ScaleYProperty, new DoubleAnimation(scaleHover, TimeSpan.FromMilliseconds(120)) { EasingFunction = ease });
            };
        }

        private static void StaggerChildren(UIElement[] items, int stepMs = 35)
        {
            var ease = new CubicEase { EasingMode = EasingMode.EaseOut };
            for (int i = 0; i < items.Length; i++)
            {
                if (items[i] == null) continue;
                items[i].Opacity = 0.0;
                items[i].BeginAnimation(UIElement.OpacityProperty, new DoubleAnimation(0.0, 1.0, TimeSpan.FromMilliseconds(190))
                {
                    BeginTime = TimeSpan.FromMilliseconds(i * stepMs),
                    EasingFunction = ease
                });
            }
        }

        private static void PulseElement(FrameworkElement el)
        {
            ScaleTransform st = el.RenderTransform as ScaleTransform;
            if (st == null && el.RenderTransform is TransformGroup)
            {
                var tg = (TransformGroup)el.RenderTransform;
                foreach (Transform t in tg.Children)
                {
                    if (t is ScaleTransform) { st = (ScaleTransform)t; break; }
                }
            }
            if (st == null)
            {
                st = new ScaleTransform(1.0, 1.0);
                el.RenderTransformOrigin = new Point(0.5, 0.5);
                el.RenderTransform = st;
            }
            var anim = new DoubleAnimationUsingKeyFrames { Duration = TimeSpan.FromMilliseconds(180) };
            anim.KeyFrames.Add(new EasingDoubleKeyFrame(0.95, KeyTime.FromPercent(0.0)));
            anim.KeyFrames.Add(new EasingDoubleKeyFrame(1.05, KeyTime.FromPercent(0.5)));
            anim.KeyFrames.Add(new EasingDoubleKeyFrame(1.0, KeyTime.FromPercent(1.0)));
            st.BeginAnimation(ScaleTransform.ScaleXProperty, anim);
            st.BeginAnimation(ScaleTransform.ScaleYProperty, anim);
        }

        private UIElement BuildMotionTab()
        {
            var sp = new StackPanel();
            sp.Children.Add(MakeText("ANIMATION & SPEED ENGINE", 12, FontWeights.Bold, ColTitleInk, _fontMain));

            _motionToggleCard = new Border
            {
                BorderBrush = B(_cfg.animations ? ColCyan : C(120, 232, 66, 70)),
                BorderThickness = new Thickness(1),
                Background = MakeCardGradientBrush(_cfg.animations),
                Margin = new Thickness(0, 8, 0, 10),
                Padding = new Thickness(12, 10, 12, 10),
                Cursor = Cursors.Hand,
                Tag = "clickable"
            };
            var dp = new DockPanel();
            var info = new StackPanel();
            info.Children.Add(MakeText("ANIMATE BUSY & WORKING .ANI LOOPS", 12, FontWeights.Bold, ColWhite, _fontMain));
            info.Children.Add(MakeText("Retimes native RIFF .ani frame durations cleanly before Registry install.", 10, FontWeights.Normal, ColDim, _fontMain));
            DockPanel.SetDock(info, Dock.Left);
            dp.Children.Add(info);

            _motionTogglePill = new Border
            {
                BorderBrush = B(_cfg.animations ? ColCyan : ColEdge),
                BorderThickness = new Thickness(1),
                Background = B(_cfg.animations ? C(140, 16, 68, 72) : ColWell),
                Padding = new Thickness(12, 4, 12, 4),
                HorizontalAlignment = HorizontalAlignment.Right,
                VerticalAlignment = VerticalAlignment.Center
            };
            _motionTogglePillTxt = MakeText(_cfg.animations ? "ON" : "OFF", 11, FontWeights.Bold, _cfg.animations ? ColCyan : ColInk, _fontMono);
            _motionTogglePill.Child = _motionTogglePillTxt;
            dp.Children.Add(_motionTogglePill);
            _motionToggleCard.Child = dp;
            AttachCyberHover(_motionToggleCard, 1.02, -1.0);
            _motionToggleCard.MouseLeftButtonUp += (s, e) =>
            {
                _cfg.animations = !_cfg.animations;
                UpdateAnimTimer();
                _motionToggleCard.BorderBrush = B(_cfg.animations ? ColCyan : C(120, 232, 66, 70));
                _motionToggleCard.Background = MakeCardGradientBrush(_cfg.animations);
                _motionTogglePill.BorderBrush = B(_cfg.animations ? ColCyan : ColEdge);
                _motionTogglePill.Background = B(_cfg.animations ? C(140, 16, 68, 72) : ColWell);
                _motionTogglePillTxt.Text = _cfg.animations ? "ON" : "OFF";
                _motionTogglePillTxt.Foreground = B(_cfg.animations ? ColCyan : ColInk);
                PulseElement(_motionToggleCard);
                RefreshUiState(_cfg.animations ? "ANIM_ON" : "ANIM_OFF");
            };
            sp.Children.Add(_motionToggleCard);

            sp.Children.Add(MakeText("SPEED MULTIPLIER", 11, FontWeights.Bold, ColDim, _fontMono));

            var spdHost = new Grid { Margin = new Thickness(0, 6, 0, 0), Height = 68 };
            var spdGrid = new Grid();
            for (int c = 0; c < 4; c++) spdGrid.ColumnDefinitions.Add(new ColumnDefinition { Width = new GridLength(1, GridUnitType.Star) });

            double[] speedSteps = { 0.5, 1.0, 1.5, 2.0 };
            int initSpeedIdx = 1;
            for (int i = 0; i < speedSteps.Length; i++)
            {
                int idx = i;
                double v = speedSteps[i];
                bool sel = Math.Abs(_cfg.speed - v) < 0.05;
                if (sel) initSpeedIdx = i;

                var b = new Border
                {
                    BorderBrush = B(C(110, 232, 66, 70)),
                    BorderThickness = new Thickness(1),
                    Background = MakeCardGradientBrush(sel),
                    Margin = i < 3 ? new Thickness(0, 0, 6, 0) : new Thickness(0),
                    Padding = new Thickness(0, 14, 0, 14),
                    Cursor = Cursors.Hand,
                    Tag = "clickable"
                };
                var st = new StackPanel { HorizontalAlignment = HorizontalAlignment.Center, VerticalAlignment = VerticalAlignment.Center };
                var lblVal = MakeText(string.Format("{0:0.0}X", v), 16, FontWeights.Bold, sel ? ColCyan : ColWhite, _fontMono, HorizontalAlignment.Center);
                var lblSub = MakeText(sel ? "SELECTED" : "SET", 9.5, FontWeights.Bold, sel ? ColCyan : ColFaint, _fontMono, HorizontalAlignment.Center);
                st.Children.Add(lblVal);
                st.Children.Add(lblSub);
                b.Child = st;
                AttachCyberHover(b, 1.04, -1.5);
                b.MouseEnter += (s, e) => { if (Math.Abs(_cfg.speed - v) >= 0.05) lblVal.Foreground = B(ColCyan); };
                b.MouseLeave += (s, e) => { if (Math.Abs(_cfg.speed - v) >= 0.05) lblVal.Foreground = B(ColWhite); };
                b.MouseLeftButtonUp += (s, e) =>
                {
                    _cfg.speed = v;
                    UpdateAnimTimer();
                    AnimateSpeedSelector(idx);
                    RefreshUiState(string.Format("SPEED_{0:0.0}X", v));
                };
                _speedCards[i] = b;
                _speedCardLabels[i] = lblVal;
                _speedCardSubs[i] = lblSub;
                Grid.SetColumn(b, i);
                spdGrid.Children.Add(b);
            }
            spdHost.Children.Add(spdGrid);

            var spdOverlay = new Canvas { IsHitTestVisible = false, Height = 68 };
            _speedSelectorTx = new TranslateTransform(initSpeedIdx * 103.5, 0);
            spdOverlay.Children.Add(new Border
            {
                Width = 97.5,
                Height = 68,
                BorderBrush = B(ColCyan),
                BorderThickness = new Thickness(1.6),
                Background = B(C(14, 94, 240, 246)),
                RenderTransform = _speedSelectorTx,
                Effect = new DropShadowEffect { Color = ColCyan, BlurRadius = 10, ShadowDepth = 0, Opacity = 0.55 }
            });
            spdHost.Children.Add(spdOverlay);

            sp.Children.Add(spdHost);
            StaggerChildren(new UIElement[] { _motionToggleCard, spdHost }, 45);
            return sp;
        }

        private UIElement BuildSystemTab()
        {
            var sp = new StackPanel();
            sp.Children.Add(MakeText("WINDOWS & CHROMIUM INTEGRATION", 12, FontWeights.Bold, ColTitleInk, _fontMain));

            var infoBox = new Border
            {
                BorderBrush = B(C(120, 232, 66, 70)),
                BorderThickness = new Thickness(1),
                Background = MakeCardGradientBrush(false),
                Margin = new Thickness(0, 8, 0, 10),
                Padding = new Thickness(12)
            };
            var lines = new StackPanel();
            lines.Children.Add(MakeText("REGISTRY TARGET", 10, FontWeights.Bold, ColDim, _fontMono));
            lines.Children.Add(MakeText(@"HKCU\Control Panel\Cursors  (17 System Slots)", 11.5, FontWeights.Bold, ColWhite, _fontMono));
            lines.Children.Add(MakeText("ACTIVE CACHE", 10, FontWeights.Bold, ColDim, _fontMono));
            lines.Children.Add(MakeText(CursorBackend.ActiveDir, 10.5, FontWeights.Normal, ColLightCoral, _fontMono));
            infoBox.Child = lines;
            sp.Children.Add(infoBox);

            var row = new Grid();
            row.ColumnDefinitions.Add(new ColumnDefinition { Width = new GridLength(1, GridUnitType.Star) });
            row.ColumnDefinitions.Add(new ColumnDefinition { Width = new GridLength(1, GridUnitType.Star) });

            var btnFolder = MakeActionTile("OPEN PACK FOLDER", "Explore .cur/.ani source", (s, e) =>
            {
                string dir = CursorBackend.GetPackDir(_cfg.theme);
                if (Directory.Exists(dir)) Process.Start("explorer.exe", dir);
            });
            btnFolder.Margin = new Thickness(0, 0, 6, 0);
            Grid.SetColumn(btnFolder, 0);
            row.Children.Add(btnFolder);

            var btnReset = MakeActionTile("RESTORE WINDOWS", "Revert to Windows Default", (s, e) => DoRestore());
            Grid.SetColumn(btnReset, 1);
            row.Children.Add(btnReset);
            sp.Children.Add(row);
            StaggerChildren(new UIElement[] { infoBox, row }, 45);
            return sp;
        }

        private Border MakeActionTile(string title, string sub, MouseButtonEventHandler onClick)
        {
            var b = new Border
            {
                BorderBrush = B(C(130, 232, 66, 70)),
                BorderThickness = new Thickness(1),
                Background = MakeCardGradientBrush(false),
                Padding = new Thickness(10, 12, 10, 12),
                Cursor = Cursors.Hand,
                Tag = "clickable"
            };
            var st = new StackPanel();
            st.Children.Add(MakeText(title, 11.5, FontWeights.Bold, ColCyan, _fontMain));
            st.Children.Add(MakeText(sub, 10, FontWeights.Normal, ColDim, _fontMain));
            b.Child = st;
            AttachCyberHover(b, 1.03, -1.5);
            b.MouseLeftButtonUp += onClick;
            return b;
        }

        private LinearGradientBrush MakeCardGradientBrush(bool hot)
        {
            var c1 = hot ? C(132, 60, 30, 44) : C(102, 110, 22, 34);
            var c2 = hot ? C(162, 20, 8, 14) : C(132, 40, 8, 14);
            var br = new LinearGradientBrush(c1, c2, new Point(0, 0), new Point(0, 1));
            br.Freeze();
            return br;
        }

        private Border BuildModuleCard(string tag, string title, BitmapSource imgSrc,
            out Border pill, out TextBlock pillTxt, MouseButtonEventHandler onClick, double height = 112)
        {
            Image unused;
            return BuildModuleCard(tag, title, imgSrc, out pill, out pillTxt, onClick, out unused, height);
        }

        private Border BuildModuleCard(string tag, string title, BitmapSource imgSrc,
            out Border pill, out TextBlock pillTxt, MouseButtonEventHandler onClick, out Image outImg, double height = 112)
        {
            var card = new Border
            {
                BorderBrush = B(C(120, 232, 66, 70)),
                BorderThickness = new Thickness(1),
                Background = MakeCardGradientBrush(false),
                Cursor = Cursors.Hand,
                Tag = "clickable",
                Height = height
            };
            var rootGrid = new Grid();
            rootGrid.Children.Add(new Rectangle { Fill = MakeHatchBrush(C(20, 255, 95, 88), 7.0), IsHitTestVisible = false });

            var sp = new StackPanel { Margin = new Thickness(6, 4, 6, 5) };
            sp.Children.Add(MakeText(tag, 8.5, FontWeights.Bold, ColDim, _fontMono));

            outImg = new Image
            {
                Width = 28,
                Height = 28,
                Source = imgSrc,
                Stretch = Stretch.Uniform,
                HorizontalAlignment = HorizontalAlignment.Center,
                Margin = new Thickness(0, 3, 0, 3)
            };
            RenderOptions.SetBitmapScalingMode(outImg, BitmapScalingMode.NearestNeighbor);
            sp.Children.Add(outImg);

            sp.Children.Add(MakeText(title, 10.5, FontWeights.Bold, ColWhite, _fontMain, HorizontalAlignment.Center));

            pill = new Border
            {
                BorderBrush = B(C(140, 232, 66, 70)),
                BorderThickness = new Thickness(1),
                Background = B(ColWell),
                Padding = new Thickness(6, 1, 6, 1),
                Margin = new Thickness(0, 3, 0, 0),
                HorizontalAlignment = HorizontalAlignment.Center
            };
            pillTxt = MakeText("USE", 9, FontWeights.Bold, ColLightCoral, _fontMono, HorizontalAlignment.Center);
            pill.Child = pillTxt;
            sp.Children.Add(pill);

            rootGrid.Children.Add(sp);
            card.Child = rootGrid;
            AttachCyberHover(card, 1.035, -1.5);
            card.MouseLeftButtonUp += (s, e) => { TriggerScanFlash(0, 290); onClick(s, e); };
            return card;
        }

        private Border BuildCompactControlCard(string tag, string title, BitmapSource imgSrc,
            out Border pill, out TextBlock pillTxt, MouseButtonEventHandler onClick, out Image outImg)
        {
            var card = new Border
            {
                BorderBrush = B(C(120, 232, 66, 70)),
                BorderThickness = new Thickness(1),
                Background = MakeCardGradientBrush(false),
                Cursor = Cursors.Hand,
                Tag = "clickable",
                Height = 32,
                Padding = new Thickness(8, 0, 8, 0)
            };
            var dp = new DockPanel { VerticalAlignment = VerticalAlignment.Center };
            outImg = new Image
            {
                Width = 18,
                Height = 18,
                Source = imgSrc,
                Stretch = Stretch.Uniform,
                Margin = new Thickness(0, 0, 6, 0)
            };
            RenderOptions.SetBitmapScalingMode(outImg, BitmapScalingMode.NearestNeighbor);
            DockPanel.SetDock(outImg, Dock.Left);
            dp.Children.Add(outImg);

            var lbl = MakeText(title, 10.5, FontWeights.Bold, ColWhite, _fontMain);
            lbl.VerticalAlignment = VerticalAlignment.Center;
            DockPanel.SetDock(lbl, Dock.Left);
            dp.Children.Add(lbl);

            pill = new Border
            {
                BorderBrush = B(C(140, 232, 66, 70)),
                BorderThickness = new Thickness(1),
                Background = B(ColWell),
                Padding = new Thickness(7, 1, 7, 1),
                HorizontalAlignment = HorizontalAlignment.Right,
                VerticalAlignment = VerticalAlignment.Center
            };
            pillTxt = MakeText("ON", 9, FontWeights.Bold, ColCyan, _fontMono);
            pill.Child = pillTxt;
            dp.Children.Add(pill);

            card.Child = dp;
            AttachCyberHover(card, 1.02, -1.0);
            card.MouseLeftButtonUp += onClick;
            return card;
        }

        private Border BuildCompactSpeedCard(out Border pill, out TextBlock pillTxt, out TextBlock speedValTxt, MouseButtonEventHandler onClick)
        {
            var card = new Border
            {
                BorderBrush = B(C(120, 232, 66, 70)),
                BorderThickness = new Thickness(1),
                Background = MakeCardGradientBrush(false),
                Cursor = Cursors.Hand,
                Tag = "clickable",
                Height = 32,
                Padding = new Thickness(8, 0, 8, 0)
            };
            var dp = new DockPanel { VerticalAlignment = VerticalAlignment.Center };
            var lbl = MakeText("SPEED", 10.5, FontWeights.Bold, ColWhite, _fontMain);
            lbl.VerticalAlignment = VerticalAlignment.Center;
            DockPanel.SetDock(lbl, Dock.Left);
            dp.Children.Add(lbl);

            speedValTxt = MakeText("1.0X", 11, FontWeights.Bold, ColCyan, _fontMono);
            speedValTxt.VerticalAlignment = VerticalAlignment.Center;
            speedValTxt.Margin = new Thickness(6, 0, 0, 0);
            DockPanel.SetDock(speedValTxt, Dock.Left);
            dp.Children.Add(speedValTxt);

            pill = new Border
            {
                BorderBrush = B(C(140, 232, 66, 70)),
                BorderThickness = new Thickness(1),
                Background = B(ColWell),
                Padding = new Thickness(7, 1, 7, 1),
                HorizontalAlignment = HorizontalAlignment.Right,
                VerticalAlignment = VerticalAlignment.Center
            };
            pillTxt = MakeText("1.0X", 9, FontWeights.Bold, ColLightCoral, _fontMono);
            pill.Child = pillTxt;
            dp.Children.Add(pill);

            card.Child = dp;
            AttachCyberHover(card, 1.02, -1.0);
            card.MouseLeftButtonUp += onClick;
            return card;
        }

        private void StyleModuleCard(Border card, Border pill, TextBlock pillTxt, bool selected, string label)
        {
            if (card == null) return;
            card.BorderBrush = B(selected ? ColCyan : C(120, 232, 66, 70));
            card.BorderThickness = new Thickness(selected ? 1.5 : 1.0);
            card.Background = MakeCardGradientBrush(selected);
            card.Effect = selected
                ? new DropShadowEffect { Color = ColCyan, BlurRadius = 8, ShadowDepth = 0, Opacity = 0.28 }
                : null;
            if (pill != null && pillTxt != null)
            {
                pill.BorderBrush = B(selected ? ColCyan : C(140, 232, 66, 70));
                pill.Background = B(selected ? C(160, 16, 68, 74) : ColWell);
                pillTxt.Text = label;
                pillTxt.Foreground = B(selected ? ColCyan : ColLightCoral);
            }
        }

        private void SwitchTab(int idx, bool animate = true)
        {
            int prevIdx = _tabIdx;
            _tabIdx = idx;
            string[] titles = { "HOME", "CURSORS", "MOTION", "SYSTEM" };
            if (_panelTitle != null) _panelTitle.Text = titles[idx];

            for (int i = 0; i < 4; i++)
            {
                bool active = (i == idx);
                if (_tabButtons[i] != null)
                {
                    foreach (UIElement el in _tabButtons[i].Children)
                    {
                        var tb = el as TextBlock;
                        if (tb != null) tb.Foreground = B(active ? ColCyan : ColTitleInk);
                    }
                    if (active && animate)
                    {
                        var nudge = new TranslateTransform(0, 2);
                        _tabButtons[i].RenderTransform = nudge;
                        var nAnim = new DoubleAnimation(2, 0, TimeSpan.FromMilliseconds(180))
                        {
                            EasingFunction = new CubicEase { EasingMode = EasingMode.EaseOut }
                        };
                        nudge.BeginAnimation(TranslateTransform.YProperty, nAnim);
                    }
                }
            }

            double targetX = 30.0 + idx * 87.0 + 17.5;
            if (_navSliderTx != null)
            {
                if (animate)
                {
                    var barAnim = new DoubleAnimation(targetX, TimeSpan.FromMilliseconds(220))
                    {
                        EasingFunction = new CubicEase { EasingMode = EasingMode.EaseOut }
                    };
                    _navSliderTx.BeginAnimation(TranslateTransform.XProperty, barAnim);
                }
                else
                {
                    _navSliderTx.BeginAnimation(TranslateTransform.XProperty, null);
                    _navSliderTx.X = targetX;
                }
            }

            if (idx == 0) _tabBody.Content = BuildHomeTab();
            else if (idx == 1) _tabBody.Content = BuildCursorsTab();
            else if (idx == 2) _tabBody.Content = BuildMotionTab();
            else _tabBody.Content = BuildSystemTab();

            if (animate && _tabBody != null && _tabSlideTx != null && idx != prevIdx)
            {
                double dir = idx > prevIdx ? 18.0 : -18.0;
                var slideAnim = new DoubleAnimation(dir, 0.0, TimeSpan.FromMilliseconds(210))
                {
                    EasingFunction = new CubicEase { EasingMode = EasingMode.EaseOut }
                };
                var fadeAnim = new DoubleAnimation(0.15, 1.0, TimeSpan.FromMilliseconds(190))
                {
                    EasingFunction = new CubicEase { EasingMode = EasingMode.EaseOut }
                };
                _tabSlideTx.BeginAnimation(TranslateTransform.XProperty, slideAnim);
                _tabBody.BeginAnimation(UIElement.OpacityProperty, fadeAnim);
            }

            RefreshUiState(null);
        }

        private void RefreshUiState(string statusMsg)
        {
            bool isBlue = _cfg.theme == "blue";
            bool isInferno = _cfg.theme == "inferno";
            bool isSky = _cfg.theme == "sky";
            bool isCrimson = !isBlue && !isInferno && !isSky;
            bool themeChanged = _lastTheme != null && _lastTheme != _cfg.theme;
            ApplyLiveThemeColors(_cfg.theme, themeChanged);
            _lastTheme = _cfg.theme;
            if (_heroImg != null)
            {
                _heroImg.Source = GetPreview(_cfg.theme, "normal.cur");
                RenderOptions.SetBitmapScalingMode(_heroImg, isCrimson ? BitmapScalingMode.HighQuality : BitmapScalingMode.NearestNeighbor);
            }
            if (_ctaImg != null) _ctaImg.Source = GetPreview(_cfg.theme, "normal.cur");
            if (_specTheme != null) _specTheme.Text = isBlue ? "CYBER BLUE" : (isInferno ? "INFERNO" : (isSky ? "SKYFALL" : "CRIMSON"));
            if (_specMotion != null) _specMotion.Text = _cfg.animations ? string.Format("FULL {0:0.0}X", _cfg.speed) : "STATIC";
            if (_heroBadge != null && _heroBadgeText != null)
            {
                _heroBadgeText.Text = _cfg.active ? "\u25C8 ACTIVE" : "DEFAULT";
                _heroBadge.BorderBrush = B(_cfg.active ? ColCyan : ColFaint);
                _heroBadgeText.Foreground = B(_cfg.active ? ColCyan : ColFaint);
            }
            if (_ctaTitle != null && _ctaDesc != null)
            {
                _ctaTitle.Text = isBlue ? "CYBER BLUE PACK" : (isInferno ? "SOLAR INFERNO PACK" : (isSky ? "SKYFALL PACK" : "CRIMSON PACK"));
                _ctaDesc.Text = isBlue
                    ? "Apply #00D8FF glitch cursors across Windows 11."
                    : (isInferno
                        ? "Apply #FF6A00 solar inferno cursors across Windows 11."
                        : (isSky
                            ? "Apply #4B74E8 skyfall indigo cursors across Windows 11."
                            : "Apply #FF5F58 glitch cursors across Windows 11."));
            }

            if (_tabIdx == 0)
            {
                int themeIdx = isBlue ? 1 : (isInferno ? 2 : (isSky ? 3 : 0));
                AnimateThemeSelector(themeIdx);
                StyleModuleCard(_cardCrimson, _pillCrimson, _pillCrimsonTxt, isCrimson, isCrimson ? "ON" : "USE");
                StyleModuleCard(_cardBlue, _pillBlue, _pillBlueTxt, isBlue, isBlue ? "ON" : "USE");
                StyleModuleCard(_cardInferno, _pillInferno, _pillInfernoTxt, isInferno, isInferno ? "ON" : "USE");
                StyleModuleCard(_cardSky, _pillSky, _pillSkyTxt, isSky, isSky ? "ON" : "USE");
                StyleModuleCard(_cardAnim, _pillAnim, _pillAnimTxt, _cfg.animations, _cfg.animations ? "ON" : "OFF");
                StyleModuleCard(_cardSpeed, _pillSpeed, _pillSpeedTxt, Math.Abs(_cfg.speed - 1.0) > 0.05, string.Format("{0:0.0}X", _cfg.speed));
                if (_speedCardVal != null) _speedCardVal.Text = string.Format("{0:0.0}X", _cfg.speed);
            }

            if (statusMsg != null && _statusText != null)
                _statusText.Text = statusMsg;
        }

        private static void AnimateBrush(SolidColorBrush br, Color target, bool animate)
        {
            if (br == null) return;
            if (!animate)
            {
                br.BeginAnimation(SolidColorBrush.ColorProperty, null);
                br.Color = target;
                return;
            }
            var anim = new ColorAnimation(target, TimeSpan.FromMilliseconds(220))
            {
                EasingFunction = new CubicEase { EasingMode = EasingMode.EaseOut }
            };
            br.BeginAnimation(SolidColorBrush.ColorProperty, anim);
        }

        private void ApplyLiveThemeColors(string theme, bool animate)
        {
            Color frost, edge, spine, head, title, cyan;
            if (theme == "blue")
            {
                frost = C(212, 10, 20, 42);
                edge = C(0, 149, 255);
                spine = C(27, 136, 255);
                head = C(56, 178, 255);
                title = C(110, 202, 255);
                cyan = C(88, 248, 255);
            }
            else if (theme == "inferno")
            {
                frost = C(212, 34, 14, 6);
                edge = C(255, 106, 0);
                spine = C(255, 85, 26);
                head = C(255, 126, 38);
                title = C(255, 159, 77);
                cyan = C(255, 216, 77);
            }
            else if (theme == "sky")
            {
                frost = C(212, 15, 20, 46);
                edge = C(93, 120, 255);
                spine = C(78, 103, 235);
                head = C(120, 144, 255);
                title = C(154, 174, 255);
                cyan = C(255, 225, 125);
            }
            else
            {
                frost = ColPanelFrost;
                edge = ColEdge;
                spine = ColSpine;
                head = ColHeadInk;
                title = ColTitleInk;
                cyan = ColCyan;
            }

            AnimateBrush(_dynFrost, frost, animate);
            AnimateBrush(_dynEdge, edge, animate);
            AnimateBrush(_dynSpine, spine, animate);
            AnimateBrush(_dynHead, head, animate);
            AnimateBrush(_dynTitle, title, animate);
            AnimateBrush(_dynCyan, cyan, animate);

            _navSliderGlow.Color = cyan;
            _scanBeamGlow.Color = cyan;
            _rimGlow.Color = cyan;
            _applyGlow.Color = cyan;
            _heroBarGlow.Color = cyan;
            _themeSelGlow.Color = cyan;
        }

        private void DoApply()
        {
            try
            {
                bool ok = CursorBackend.Apply(_cfg.theme, _cfg.animations, _cfg.speed);
                _cfg.active = true;
                TriggerScanFlash(0, 380);
                RefreshUiState(ok ? ("APPLIED_" + _cfg.theme.ToUpperInvariant()) : "REG_UPDATED");
            }
            catch (Exception ex)
            {
                RefreshUiState("ERR: " + ex.Message);
            }
        }

        private void DoRestore()
        {
            try
            {
                CursorBackend.RestoreDefaults();
                _cfg.active = false;
                TriggerScanFlash(0, 360);
                RefreshUiState("RESTORED_DEFAULT");
            }
            catch (Exception ex)
            {
                RefreshUiState("ERR: " + ex.Message);
            }
        }

        private TextBlock AddSpec(Grid g, int row, int col, string label, string val)
        {
            var sp = new StackPanel { Margin = new Thickness(0, 1, 8, 2) };
            sp.Children.Add(MakeText(label, 9, FontWeights.Bold, ColDim, _fontMono));
            var v = MakeText(val, 11.5, FontWeights.Bold, ColWhite, _fontMain);
            sp.Children.Add(v);
            Grid.SetRow(sp, row);
            Grid.SetColumn(sp, col);
            g.Children.Add(sp);
            return v;
        }

        private TextBlock MakeText(string text, double size, FontWeight weight, Color col, FontFamily ff, HorizontalAlignment align = HorizontalAlignment.Left)
        {
            return new TextBlock
            {
                Text = text,
                FontSize = size,
                FontWeight = weight,
                Foreground = B(col),
                FontFamily = ff,
                HorizontalAlignment = align
            };
        }

        private Button MakeChromeBtn(string sym, RoutedEventHandler onClick)
        {
            var btn = new Button
            {
                Content = sym,
                FontSize = 13,
                FontWeight = FontWeights.Bold,
                Foreground = B(ColDim),
                Background = Brushes.Transparent,
                BorderThickness = new Thickness(0),
                Width = 24,
                Height = 24,
                Cursor = Cursors.Hand
            };
            btn.Click += onClick;
            return btn;
        }

        private Border MakeKeyCap(string key, MouseButtonEventHandler onClick)
        {
            var b = new Border
            {
                Width = 20,
                Height = 20,
                BorderBrush = B(C(140, 232, 66, 70)),
                BorderThickness = new Thickness(1),
                Background = B(C(140, 22, 10, 14)),
                VerticalAlignment = VerticalAlignment.Center,
                HorizontalAlignment = HorizontalAlignment.Center,
                Cursor = Cursors.Hand,
                Tag = "clickable"
            };
            b.Child = MakeText(key, 10, FontWeights.Bold, ColDim, _fontMono, HorizontalAlignment.Center);
            AttachCyberHover(b, 1.1, -1.0);
            b.MouseLeftButtonUp += onClick;
            return b;
        }

        private Button MakeFooterBtn(string label, RoutedEventHandler onClick)
        {
            var b = new Button
            {
                Content = label,
                FontSize = 10.5,
                FontWeight = FontWeights.Bold,
                FontFamily = _fontMono,
                Foreground = B(ColLightCoral),
                Background = B(C(180, 28, 12, 17)),
                BorderBrush = B(C(120, 232, 66, 70)),
                BorderThickness = new Thickness(1),
                Padding = new Thickness(10, 3, 10, 3),
                Margin = new Thickness(6, 0, 0, 0),
                Cursor = Cursors.Hand
            };
            b.Click += onClick;
            AttachCyberHover(b, 1.05, -1.0);
            return b;
        }

        private void OnWindowKeyDown(object sender, KeyEventArgs e)
        {
            if (e.Key == Key.Q) SwitchTab((_tabIdx + 3) % 4);
            else if (e.Key == Key.E) SwitchTab((_tabIdx + 1) % 4);
            else if (e.Key == Key.F) DoApply();
            else if (e.Key == Key.Escape) WindowState = WindowState.Minimized;
        }

        private static bool IsInteractiveOrigin(DependencyObject obj)
        {
            while (obj != null)
            {
                if (obj is System.Windows.Controls.Primitives.ButtonBase) return true;
                var fe = obj as FrameworkElement;
                if (fe != null && "clickable".Equals(fe.Tag)) return true;
                obj = VisualTreeHelper.GetParent(obj);
            }
            return false;
        }

        private void OnPanelBackgroundDown(object sender, MouseButtonEventArgs e)
        {
            if (IsInteractiveOrigin(e.OriginalSource as DependencyObject)) return;
            OnDragAreaDown(sender, e);
        }

        private void PlayBootSequence()
        {
            var ease = new CubicEase { EasingMode = EasingMode.EaseOut };

            if (_headPanel != null)
            {
                var hTx = new TranslateTransform(0, -10);
                _headPanel.RenderTransform = hTx;
                _headPanel.Opacity = 0.0;
                hTx.BeginAnimation(TranslateTransform.YProperty, new DoubleAnimation(-10, 0, TimeSpan.FromMilliseconds(260)) { EasingFunction = ease });
                _headPanel.BeginAnimation(UIElement.OpacityProperty, new DoubleAnimation(0, 1, TimeSpan.FromMilliseconds(240)) { EasingFunction = ease });
            }

            if (_headRule != null)
            {
                _headRule.Width = 0;
                _headRule.BeginAnimation(FrameworkElement.WidthProperty, new DoubleAnimation(0, 382, TimeSpan.FromMilliseconds(320))
                {
                    BeginTime = TimeSpan.FromMilliseconds(70),
                    EasingFunction = ease
                });
            }

            if (_spineHost != null)
            {
                var sSc = new ScaleTransform(1.0, 0.05);
                _spineHost.RenderTransformOrigin = new Point(0.5, 0.0);
                _spineHost.RenderTransform = sSc;
                _spineHost.Opacity = 0.0;
                sSc.BeginAnimation(ScaleTransform.ScaleYProperty, new DoubleAnimation(0.05, 1.0, TimeSpan.FromMilliseconds(280))
                {
                    BeginTime = TimeSpan.FromMilliseconds(40),
                    EasingFunction = ease
                });
                _spineHost.BeginAnimation(UIElement.OpacityProperty, new DoubleAnimation(0, 1, TimeSpan.FromMilliseconds(200))
                {
                    BeginTime = TimeSpan.FromMilliseconds(40)
                });
            }

            if (_panelRoot != null)
            {
                var pTg = new TransformGroup();
                var pSc = new ScaleTransform(1.0, 0.94);
                var pTx = new TranslateTransform(0, 12);
                pTg.Children.Add(pSc);
                pTg.Children.Add(pTx);
                _panelRoot.RenderTransformOrigin = new Point(0.5, 0.0);
                _panelRoot.RenderTransform = pTg;
                _panelRoot.Opacity = 0.0;

                pSc.BeginAnimation(ScaleTransform.ScaleYProperty, new DoubleAnimation(0.94, 1.0, TimeSpan.FromMilliseconds(260))
                {
                    BeginTime = TimeSpan.FromMilliseconds(50),
                    EasingFunction = ease
                });
                pTx.BeginAnimation(TranslateTransform.YProperty, new DoubleAnimation(12, 0, TimeSpan.FromMilliseconds(260))
                {
                    BeginTime = TimeSpan.FromMilliseconds(50),
                    EasingFunction = ease
                });
                _panelRoot.BeginAnimation(UIElement.OpacityProperty, new DoubleAnimation(0, 1, TimeSpan.FromMilliseconds(230))
                {
                    BeginTime = TimeSpan.FromMilliseconds(50),
                    EasingFunction = ease
                });
            }

            TriggerScanFlash(110, 460);
        }

        private void TriggerScanFlash(int delayMs, int durationMs)
        {
            var ease = new CubicEase { EasingMode = EasingMode.EaseOut };
            if (_bootScanWrap != null && _bootScanTx != null)
            {
                var sweepEase = new CubicEase { EasingMode = EasingMode.EaseInOut };
                _bootScanWrap.BeginAnimation(UIElement.OpacityProperty, new DoubleAnimationUsingKeyFrames
                {
                    BeginTime = TimeSpan.FromMilliseconds(delayMs),
                    KeyFrames =
                    {
                        new LinearDoubleKeyFrame(0.0, KeyTime.FromTimeSpan(TimeSpan.FromMilliseconds(0))),
                        new LinearDoubleKeyFrame(0.95, KeyTime.FromTimeSpan(TimeSpan.FromMilliseconds(durationMs * 0.17))),
                        new LinearDoubleKeyFrame(0.90, KeyTime.FromTimeSpan(TimeSpan.FromMilliseconds(durationMs * 0.78))),
                        new LinearDoubleKeyFrame(0.0, KeyTime.FromTimeSpan(TimeSpan.FromMilliseconds(durationMs))),
                    }
                });
                _bootScanTx.BeginAnimation(TranslateTransform.YProperty, new DoubleAnimation(-35, PanelH + 10, TimeSpan.FromMilliseconds(durationMs))
                {
                    BeginTime = TimeSpan.FromMilliseconds(delayMs),
                    EasingFunction = sweepEase
                });
            }

            if (_bootRimTrace != null)
            {
                int rimDur = durationMs + 80;
                _bootRimTrace.BeginAnimation(Shape.StrokeDashOffsetProperty, new DoubleAnimation(0, -280, TimeSpan.FromMilliseconds(rimDur))
                {
                    BeginTime = TimeSpan.FromMilliseconds(Math.Max(0, delayMs - 20)),
                    EasingFunction = ease
                });
                _bootRimTrace.BeginAnimation(UIElement.OpacityProperty, new DoubleAnimationUsingKeyFrames
                {
                    BeginTime = TimeSpan.FromMilliseconds(Math.Max(0, delayMs - 20)),
                    KeyFrames =
                    {
                        new LinearDoubleKeyFrame(0.95, KeyTime.FromTimeSpan(TimeSpan.FromMilliseconds(30))),
                        new LinearDoubleKeyFrame(0.85, KeyTime.FromTimeSpan(TimeSpan.FromMilliseconds(rimDur * 0.74))),
                        new LinearDoubleKeyFrame(0.0, KeyTime.FromTimeSpan(TimeSpan.FromMilliseconds(rimDur))),
                    }
                });
            }
        }

        private void OnDragAreaDown(object sender, MouseButtonEventArgs e)
        {
            if (e.LeftButton != MouseButtonState.Pressed) return;
            try
            {
                DragMove();
            }
            catch { }
        }

        private void OnSourceInitialized(object sender, EventArgs e)
        {
            _hwnd = new WindowInteropHelper(this).Handle;
            int noRound = Native.DWMWCP_DONOTROUND;
            Native.DwmSetWindowAttribute(_hwnd, Native.DWMWA_WINDOW_CORNER_PREFERENCE, ref noRound, 4);
        }

        private void OnWindowClosed(object sender, EventArgs e)
        {
            if (_animTimer != null) _animTimer.Stop();
        }
    }

    internal static class Program
    {
        [STAThread]
        private static void Main()
        {
            var app = new Application();
            app.ShutdownMode = ShutdownMode.OnMainWindowClose;
            var win = new MainFrameWindow();
            app.Run(win);
        }
    }
}
