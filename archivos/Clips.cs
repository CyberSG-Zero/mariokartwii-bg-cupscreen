// Extrae los clips de las 32 pistas originales de cup_select.thp (copia del juego del usuario)
// y los escribe en el formato de Track Previews: cabecera TPVD + un TPL CMPR por fotograma.
using System;
using System.Collections.Generic;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.IO;
using System.Runtime.InteropServices;
using System.Threading.Tasks;

public static class Clips
{
    const int W = 672, H = 360, CellW = 336, CellH = 180, FramesPerTrack = 120;
    // [copa][fila], IDs de Retro Rewind 6.14.3
    static readonly string[][] Ids = {
        new[]{"158","159","15a","15b"}, new[]{"15c","15d","15e","15f"}, new[]{"160","161","162","163"}, new[]{"164","165","166","167"},
        new[]{"139","149","106","11b"}, new[]{"11d","125","14d","13f"}, new[]{"14c","133","120","13d"}, new[]{"109","155","143","11f"} };

    static uint U32(byte[] d, int o) { return (uint)(d[o] << 24 | d[o + 1] << 16 | d[o + 2] << 8 | d[o + 3]); }
    static void Put32(byte[] d, int o, uint v) { d[o] = (byte)(v >> 24); d[o + 1] = (byte)(v >> 16); d[o + 2] = (byte)(v >> 8); d[o + 3] = (byte)v; }

    public static int Extract(string thp, string folder)
    {
        var frames = new List<byte[]>();
        using (var f = File.OpenRead(thp))
        {
            byte[] h = Read(f, 0, 0x30);
            if (U32(h, 0) != 0x54485000) throw new InvalidDataException("cup_select.thp no es un video THP");
            int count = (int)U32(h, 20); uint size = U32(h, 24); long pos = U32(h, 0x28);
            int comps = (int)U32(Read(f, U32(h, 0x20), 4), 0);
            if (count != FramesPerTrack * 4) throw new InvalidDataException("cup_select.thp tiene un numero de fotogramas inesperado");
            for (int i = 0; i < count; ++i)
            {
                byte[] d = Read(f, pos, (int)size);
                byte[] jpeg = null;
                if (Used(i)) { jpeg = new byte[U32(d, 8)]; Array.Copy(d, 8 + 4 * comps, jpeg, 0, jpeg.Length); }
                frames.Add(jpeg);
                pos += size; size = U32(d, 0);
            }
        }
        int written = 0;
        for (int row = 0; row < 4; ++row)
        {
            var wanted = new bool[8]; bool any = false;
            for (int c = 0; c < 8; ++c)
            {
                string id = Ids[c][row];
                // No pisar los videos o fotos que ya tenga el usuario.
                wanted[c] = !File.Exists(Path.Combine(folder, "tv_" + id + ".bin")) && !File.Exists(Path.Combine(folder, "tp_" + id + ".tpl"));
                any |= wanted[c];
            }
            if (!any) continue;
            var list = new List<int>();
            for (int i = row * FramesPerTrack; i < (row + 1) * FramesPerTrack; ++i) if (Used(i)) list.Add(i);
            var result = new byte[list.Count][][];
            Parallel.For(0, list.Count, n => { result[n] = Cells(frames[list[n]], wanted); });
            for (int c = 0; c < 8; ++c)
            {
                if (!wanted[c]) continue;
                string dest = Path.Combine(folder, "tv_" + Ids[c][row] + ".bin");
                using (var o = File.Create(dest + ".tmp"))
                {
                    var head = new byte[0x20];
                    Put32(head, 0, 0x54505644); Put32(head, 4, 1); Put32(head, 8, (uint)list.Count); Put32(head, 12, (uint)result[0][c].Length); Put32(head, 16, 2);
                    o.Write(head, 0, head.Length);
                    foreach (var frame in result) o.Write(frame[c], 0, frame[c].Length);
                }
                File.Move(dest + ".tmp", dest);
                ++written;
            }
        }
        return written;
    }

    // 30 fps, sin los dos fotogramas del corte entre pistas.
    static bool Used(int i) { return i % FramesPerTrack >= 2 && i % 2 == 0; }

    static byte[] Read(Stream f, long pos, int n)
    {
        var b = new byte[n]; f.Position = pos; int got = 0;
        while (got < n) { int r = f.Read(b, got, n - got); if (r <= 0) throw new EndOfStreamException("cup_select.thp esta incompleto"); got += r; }
        return b;
    }

    // Los JPEG de un THP no llevan el byte 00 de relleno tras FF en los datos comprimidos.
    static byte[] Stuff(byte[] j)
    {
        int s = 2;
        while (!(j[s] == 0xFF && j[s + 1] == 0xDA)) s += 2 + (j[s + 2] << 8 | j[s + 3]);
        s += 2 + (j[s + 2] << 8 | j[s + 3]);
        int e = j.Length - 2;
        while (e > s && !(j[e] == 0xFF && j[e + 1] == 0xD9)) --e;
        if (e <= s) throw new InvalidDataException("fotograma sin final");
        var o = new MemoryStream(j.Length + 1024);
        o.Write(j, 0, s);
        for (int i = s; i < e; ++i) { o.WriteByte(j[i]); if (j[i] == 0xFF) o.WriteByte(0); }
        o.WriteByte(0xFF); o.WriteByte(0xD9);
        return o.ToArray();
    }

    static byte[][] Cells(byte[] jpeg, bool[] wanted)
    {
        var r = new byte[8][];
        using (var img = new Bitmap(new MemoryStream(Stuff(jpeg))))
        {
            for (int c = 0; c < 8; ++c)
            {
                if (!wanted[c]) continue;
                using (var b = new Bitmap(W, H, PixelFormat.Format24bppRgb))
                {
                    using (var g = Graphics.FromImage(b))
                    using (var a = new ImageAttributes())
                    {
                        a.SetWrapMode(WrapMode.TileFlipXY);
                        g.InterpolationMode = InterpolationMode.HighQualityBicubic; g.PixelOffsetMode = PixelOffsetMode.HighQuality;
                        g.DrawImage(img, new Rectangle(0, 0, W, H), c / 4 * CellW, c % 4 * CellH, CellW, CellH, GraphicsUnit.Pixel, a);
                    }
                    var l = b.LockBits(new Rectangle(0, 0, W, H), ImageLockMode.ReadOnly, PixelFormat.Format24bppRgb);
                    var px = new byte[l.Stride * H]; Marshal.Copy(l.Scan0, px, 0, px.Length); b.UnlockBits(l);
                    r[c] = Tpl(px, l.Stride);
                }
            }
        }
        return r;
    }

    static byte[] Tpl(byte[] px, int stride)
    {
        var o = new byte[0x40 + W * H / 2];
        Put32(o, 0, 0x0020AF30); Put32(o, 4, 1); Put32(o, 8, 0xC); Put32(o, 12, 0x14);
        Put32(o, 0x14, (uint)(H << 16 | W)); Put32(o, 0x18, 14); Put32(o, 0x1C, 0x40); Put32(o, 0x28, 1); Put32(o, 0x2C, 1);
        int p = 0x40; var c = new float[48];
        for (int by = 0; by < H; by += 8) for (int bx = 0; bx < W; bx += 8)
            for (int s = 0; s < 4; ++s, p += 8)
            {
                int x0 = bx + (s & 1) * 4, y0 = by + (s >> 1) * 4;
                for (int i = 0; i < 16; ++i)
                {
                    int q = (y0 + i / 4) * stride + (x0 + i % 4) * 3;
                    c[i * 3] = px[q + 2]; c[i * 3 + 1] = px[q + 1]; c[i * 3 + 2] = px[q];
                }
                Block(c, o, p);
            }
        return o;
    }

    static int Clamp(double v, int max) { int r = (int)Math.Round(v); return r < 0 ? 0 : r > max ? max : r; }
    static int Pack(float[] m, float[] v, float t)
    {
        return Clamp((m[0] + v[0] * t) * 31 / 255, 31) << 11 | Clamp((m[1] + v[1] * t) * 63 / 255, 63) << 5 | Clamp((m[2] + v[2] * t) * 31 / 255, 31);
    }

    // DXT1 big-endian con los extremos sobre el eje principal del bloque.
    static void Block(float[] c, byte[] o, int p)
    {
        var m = new float[3]; var v = new float[] { 1, 1, 1 }; var k = new float[9];
        for (int i = 0; i < 48; ++i) m[i % 3] += c[i] / 16;
        for (int i = 0; i < 16; ++i) for (int a = 0; a < 3; ++a) for (int b = 0; b < 3; ++b) k[a * 3 + b] += (c[i * 3 + a] - m[a]) * (c[i * 3 + b] - m[b]);
        for (int it = 0; it < 6; ++it)
        {
            float x = k[0] * v[0] + k[1] * v[1] + k[2] * v[2], y = k[3] * v[0] + k[4] * v[1] + k[5] * v[2], z = k[6] * v[0] + k[7] * v[1] + k[8] * v[2];
            float n = Math.Max((float)Math.Sqrt(x * x + y * y + z * z), 1e-6f); v[0] = x / n; v[1] = y / n; v[2] = z / n;
        }
        float lo = float.MaxValue, hi = float.MinValue;
        for (int i = 0; i < 16; ++i)
        {
            float t = (c[i * 3] - m[0]) * v[0] + (c[i * 3 + 1] - m[1]) * v[1] + (c[i * 3 + 2] - m[2]) * v[2];
            lo = Math.Min(lo, t); hi = Math.Max(hi, t);
        }
        int c0 = Pack(m, v, hi), c1 = Pack(m, v, lo);
        if (c0 < c1) { int t = c0; c0 = c1; c1 = t; }
        uint bits = 0;
        if (c0 != c1) // con colores iguales el formato activa la transparencia: se deja el indice 0
        {
            var pal = new float[12];
            for (int j = 0; j < 2; ++j) { int q = j == 0 ? c0 : c1; pal[j * 3] = (q >> 11) * 255f / 31; pal[j * 3 + 1] = (q >> 5 & 63) * 255f / 63; pal[j * 3 + 2] = (q & 31) * 255f / 31; }
            for (int a = 0; a < 3; ++a) { pal[6 + a] = (pal[a] * 5 + pal[3 + a] * 3) / 8; pal[9 + a] = (pal[a] * 3 + pal[3 + a] * 5) / 8; }
            for (int i = 0; i < 16; ++i)
            {
                int best = 0; float bd = float.MaxValue;
                for (int j = 0; j < 4; ++j)
                {
                    float x = c[i * 3] - pal[j * 3], y = c[i * 3 + 1] - pal[j * 3 + 1], z = c[i * 3 + 2] - pal[j * 3 + 2], e = x * x + y * y + z * z;
                    if (e < bd) { bd = e; best = j; }
                }
                bits |= (uint)best << (30 - 2 * i);
            }
        }
        o[p] = (byte)(c0 >> 8); o[p + 1] = (byte)c0; o[p + 2] = (byte)(c1 >> 8); o[p + 3] = (byte)c1; Put32(o, p + 4, bits);
    }
}
