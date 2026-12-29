// Crea bg.brlyt.<menu>: el fondo de menú de Retro Rewind (leído de la instalación del usuario)
// más un panel oculto llamado "track_preview", donde el mod dibuja el video de cada pista.
using System;
using System.Collections.Generic;
using System.IO;
using System.Text;

public static class Fondo
{
    // En panorámico 608 unidades ocupan 16:9; el margen extra cubre ventanas algo más anchas (hasta 1.92:1).
    const float W = 656, H = 492;
    const short Brillo = 0x90; // 0x00 negro .. 0xFF imagen sin oscurecer

    static int U32(byte[] d, int o) { return d[o] << 24 | d[o + 1] << 16 | d[o + 2] << 8 | d[o + 3]; }

    class Salida : MemoryStream
    {
        public Salida Bytes(params byte[] b) { Write(b, 0, b.Length); return this; }
        public Salida U16(int v) { return Bytes((byte)(v >> 8), (byte)v); }
        public Salida U32(int v) { return U16(v >> 16).U16(v); }
        public Salida F(params float[] v) { foreach (var x in v) { var b = BitConverter.GetBytes(x); Array.Reverse(b); Bytes(b); } return this; }
        public Salida Nombre(string s, int n) { var b = new byte[n]; Encoding.ASCII.GetBytes(s, 0, s.Length, b, 0); return Bytes(b); }
        public Salida Repetir(byte v, int n) { for (int i = 0; i < n; ++i) WriteByte(v); return this; }
    }

    public static void Crear(string szs, string destino)
    {
        File.WriteAllBytes(destino, Anadir(Extraer(Yaz0(File.ReadAllBytes(szs)), "bg/blyt/bg.brlyt")));
    }

    static byte[] Yaz0(byte[] d)
    {
        if (Encoding.ASCII.GetString(d, 0, 4) != "Yaz0") return d;
        var o = new byte[U32(d, 4)]; int n = 0, p = 16;
        while (n < o.Length)
        {
            int c = d[p++];
            for (int b = 0; b < 8 && n < o.Length; ++b)
            {
                if ((c & 0x80 >> b) != 0) { o[n++] = d[p++]; continue; }
                int x = d[p], y = d[p + 1]; p += 2;
                int dist = ((x & 15) << 8 | y) + 1, largo = x >> 4;
                largo = largo == 0 ? d[p++] + 0x12 : largo + 2;
                for (int k = 0; k < largo && n < o.Length; ++k, ++n) o[n] = o[n - dist];
            }
        }
        return o;
    }

    static byte[] Extraer(byte[] d, string buscado)
    {
        int raiz = U32(d, 4), n = U32(d, raiz + 8), textos = raiz + n * 12;
        var fin = new Stack<int>(); var ruta = new Stack<string>(); fin.Push(n); ruta.Push("");
        for (int i = 1; i < n; ++i)
        {
            int e = raiz + i * 12, t = U32(d, e), a = U32(d, e + 4), b = U32(d, e + 8), s = textos + (t & 0xFFFFFF), f = Array.IndexOf(d, (byte)0, s);
            while (i >= fin.Peek()) { fin.Pop(); ruta.Pop(); }
            string nombre = ruta.Peek() + Encoding.ASCII.GetString(d, s, f - s);
            if (t >> 24 != 0) { fin.Push(b); ruta.Push(nombre + "/"); }
            else if (nombre.EndsWith(buscado)) { var r = new byte[b]; Array.Copy(d, a, r, 0, b); return r; }
        }
        throw new InvalidDataException("bg.brlyt no encontrado");
    }

    static byte[] Anadir(byte[] src)
    {
        var o = new Salida(); int secciones = 0, material = -1; bool puesto = false;
        for (int pos = 16; pos < src.Length;)
        {
            string tipo = Encoding.ASCII.GetString(src, pos, 4); int largo = U32(src, pos + 4);
            var cuerpo = new byte[largo - 8]; Array.Copy(src, pos + 8, cuerpo, 0, cuerpo.Length); pos += largo;
            if (tipo == "mat1") { material = cuerpo[0] << 8 | cuerpo[1]; cuerpo = Materiales(cuerpo, material, largo); }
            o.Nombre(tipo, 4).U32(cuerpo.Length + 8).Bytes(cuerpo); ++secciones;
            if (!puesto && tipo == "pic1" && Encoding.ASCII.GetString(cuerpo, 4, 16).TrimEnd('\0') == "color")
            {
                o.Nombre("pic1", 4).U32(128).Bytes(0, 4, 0xFF, 0).Nombre("track_preview", 16).Repetir(0, 8)
                 .F(0, 0, 1000, 0, 0, 0, 1, 1, W, H).Repetir(0xFF, 16).U16(material).Bytes(1, 0).F(0, 0, 1, 0, 0, 1, 1, 1);
                ++secciones; puesto = true;
            }
        }
        if (!puesto || material < 0) throw new InvalidDataException("bg.brlyt tiene un formato inesperado");
        var r = new Salida(); var cab = new byte[8]; Array.Copy(src, cab, 8);
        return r.Bytes(cab).U32(16 + (int)o.Length).U16(16).U16(secciones).Bytes(o.ToArray()).ToArray();
    }

    static byte[] Materiales(byte[] c, int n, int largo)
    {
        var o = new Salida(); o.U16(n + 1).U16(0);
        for (int i = 0; i < n; ++i) o.U32(U32(c, 4 + 4 * i) + 4);
        o.U32(largo + 4);
        var resto = new byte[c.Length - 4 - 4 * n]; Array.Copy(c, 4 + 4 * n, resto, 0, resto.Length); o.Bytes(resto);
        o.Nombre("track_preview", 20).Repetir(0, 8).U16(Brillo).U16(Brillo).U16(Brillo).U16(0xFF);
        for (int i = 0; i < 4; ++i) o.U16(0xFF);
        return o.Repetir(0xFF, 16).U32(0x111).U32(0).F(0, 0, 0, 1, 1).Bytes(1, 4, 0x1E, 0).ToArray();
    }
}
