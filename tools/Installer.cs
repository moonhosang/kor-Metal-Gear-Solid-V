// METAL GEAR SOLID V: THE PHANTOM PAIN 한국어 패치 설치기 (.NET Framework 4, 추가 설치 불필요)
// payload 에는 게임 원본과의 차이만 들어 있다. 원본은 사용자의 게임 폴더에서 읽고, 확인값이 모두 맞을 때만 파일을 바꾼다.
// 큰 .dat 파일은 다시 쓰지 않는다. 한국어로 바꾼 항목을 파일 끝에 덧붙이고, 맨 앞 목차에서 그 항목의 위치만 고친다.
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.IO.Compression;
using System.Linq;
using System.Reflection;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;
using System.Threading.Tasks;
using System.Windows.Forms;
using Microsoft.Win32;
[assembly: AssemblyTitle("MGSV TPP Korean Patch")]
[assembly: AssemblyVersion("1.1.0.0")]

class Patch
{
    const string UndoFile = "KoreanPatch_undo.bin";                // 설치 전 목차와 파일 길이. 복원할 때 필요
    readonly string game; readonly Action<string, int> log;
    class Op { public int New, Pos, Len; }                         // 새 바이트 New개 다음에, 원본(또는 앞서 나온 새 바이트 모음) Pos에서 Len개 복사
    class Item { public int Index; public ulong Id; public bool Zip; public byte[] Src, Dst, Lit, Key; public Op[] Ops; }     // Key: 스크립트처럼 한 번 더 암호화된 항목의 머리(표시 4바이트 + 열쇠 4바이트)
    class Dat { public string Path; public long Size; public int Head; public byte[] Sha; public Item[] Items; }
    class Undo { public string Path; public long Size, NewSize; public byte[] Head; }
    public Patch(string g, Action<string, int> l) { game = g; log = l; }
    string At(string rel) { return Path.Combine(game, "master", rel.Replace('/', '\\')); }
    string UndoPath { get { return Path.Combine(game, UndoFile); } }
    public bool Installed { get { return File.Exists(UndoPath); } }
    public static bool Valid(string g)
    {
        try { return !string.IsNullOrEmpty(g) && new[] { "mgsvtpp.exe", "master\\data1.dat", "master\\0\\00.dat" }.All(f => File.Exists(Path.Combine(g, f))); }
        catch (ArgumentException) { return false; }
    }
    public static bool Running() { return Process.GetProcessesByName("mgsvtpp").Length > 0 || Process.GetProcessesByName("mgsvmgo").Length > 0; }
    static byte[] Hash(byte[] b) { using (var s = SHA1.Create()) return s.ComputeHash(b); }
    static byte[] Need(Stream f, long at, int n)
    {
        f.Position = at; var b = new byte[n]; int k = 0; while (k < n) { int r = f.Read(b, k, n - k); if (r <= 0) throw new EndOfStreamException("파일이 잘려 있습니다."); k += r; } return b;
    }

    static List<Dat> Load()
    {
        var l = new List<Dat>();
        using (var s = Assembly.GetExecutingAssembly().GetManifestResourceStream("payload"))
        using (var z = new DeflateStream(s, CompressionMode.Decompress))
        using (var r = new BinaryReader(new BufferedStream(z, 1 << 16)))
            for (int n = r.ReadInt32(); n > 0; n--)
            {
                var d = new Dat { Path = Encoding.UTF8.GetString(r.ReadBytes(r.ReadInt32())), Size = r.ReadInt64(), Head = r.ReadInt32(), Sha = r.ReadBytes(20) }; d.Items = new Item[r.ReadInt32()];
                for (int i = 0; i < d.Items.Length; i++)
                {
                    var t = d.Items[i] = new Item { Index = r.ReadInt32(), Id = r.ReadUInt64(), Zip = r.ReadInt32() != 0, Src = r.ReadBytes(20), Dst = r.ReadBytes(20) }; t.Ops = new Op[r.ReadInt32()]; int k = 0;
                    for (int j = 0; j < t.Ops.Length; j++) { t.Ops[j] = new Op { New = r.ReadInt32(), Pos = r.ReadInt32(), Len = r.ReadInt32() }; k += t.Ops[j].New; }
                    t.Lit = r.ReadBytes(k);
                }
                l.Add(d);
            }
        return l;
    }
    static byte[] Apply(byte[] a, Item t, MemoryStream pool)
    {
        var o = new byte[t.Ops.Sum(x => x.New + x.Len)]; int w = 0, q = 0;
        foreach (var x in t.Ops)
        {
            Buffer.BlockCopy(t.Lit, q, o, w, x.New); pool.Write(t.Lit, q, x.New); q += x.New; w += x.New;
            if (x.Pos < a.Length) Buffer.BlockCopy(a, x.Pos, o, w, x.Len); else Buffer.BlockCopy(pool.GetBuffer(), x.Pos - a.Length, o, w, x.Len);
            w += x.Len;
        }
        return o;
    }

    // ---- 게임 묶음 파일(QAR 1판). 머리 32바이트와 목차는 고정값 XOR, 항목 내용은 항목 번호로 정해지는 88바이트 열쇠 XOR
    static readonly uint[] T = { 0x41441043, 0x11C22050, 0xD05608C3, 0x532C7319 }, T1 = { 0xBB8ADEDB, 0x65229958, 0x08453206, 0x88121302, 0x4C344955, 0x2C02F10C, 0x4887F823, 0xF3818583 };
    static readonly int[] E = { 0, 0, 1, 2, 3, 0, 0, 1 };
    static uint Mask(int i, int half) { return T[(i + (8 * i + 4 * half) / 5) % 4]; }
    static void Crypt(byte[] d, uint lo)
    {
        var k = new byte[88]; for (int b = 0; b < 11; b++) { int x = 2 * (int)((lo + (uint)(8 * b / 11)) % 4); BitConverter.GetBytes(T1[x]).CopyTo(k, 8 * b); BitConverter.GetBytes(T1[x + 1]).CopyTo(k, 8 * b + 4); }
        for (int i = 0; i < d.Length; i++) d[i] ^= k[i % 88];
    }
    // 스크립트(.lua) 항목의 두 번째 XOR. 열쇠는 항목 머리에 들어 있고, 다시 넣을 때도 같은 열쇠를 쓴다
    static void Script(byte[] d, int from, uint key)
    {
        uint k = key | ((key ^ 25974) & 0xFFFF) << 16; unchecked { for (int i = from; i + 4 <= d.Length; i += 4) { BitConverter.GetBytes(U(d, i) ^ k).CopyTo(d, i); k = 278 * key + 48828125 * k; } }
    }
    static uint U(byte[] b, int i) { return BitConverter.ToUInt32(b, i); }
    static byte[] Read(Stream f, byte[] head, Item t)
    {
        uint b = U(head, 32 + 8 * t.Index + 4) ^ Mask(t.Index, 1); long at = (long)(b >> 8) << 10; var h = Need(f, at, 32); var v = new uint[4]; for (int i = 0; i < 4; i++) v[i] = U(h, 4 * i) ^ T[E[i]];
        if (((ulong)v[1] << 32 | v[0]) != t.Id) throw new Exception("항목 번호가 다릅니다."); var d = Need(f, at + 32, (int)v[2]); Crypt(d, v[0]);
        if (d.Length >= 16 && U(d, 0) == 0xE3F8EFE6) { t.Key = d.Take(8).ToArray(); Script(d, 16, U(d, 4)); return d.Skip(16).ToArray(); }
        if (v[2] == v[3]) return d;
        var o = new MemoryStream(); using (var z = new DeflateStream(new MemoryStream(d, 2, d.Length - 6), CompressionMode.Decompress)) z.CopyTo(o); return o.ToArray();
    }
    static byte[] Entry(Item t, byte[] d)
    {
        if (t.Key != null) { var x = new byte[16 + d.Length]; t.Key.CopyTo(x, 0); BitConverter.GetBytes(d.Length).CopyTo(x, 8); BitConverter.GetBytes(d.Length).CopyTo(x, 12); d.CopyTo(x, 16); Script(x, 16, U(t.Key, 4)); d = x; }
        int full = d.Length;
        if (t.Zip)
        {
            var m = new MemoryStream(); m.WriteByte(0x78); m.WriteByte(0xDA); using (var z = new DeflateStream(m, CompressionLevel.Optimal, true)) z.Write(d, 0, d.Length);
            uint a = 1, b = 0; foreach (byte x in d) { a = (a + x) % 65521; b = (b + a) % 65521; } uint c = b << 16 | a; for (int i = 3; i >= 0; i--) m.WriteByte((byte)(c >> 8 * i)); d = m.ToArray();
            if (d.Length == full) throw new Exception("압축 크기가 원래 크기와 같습니다.");
        }
        byte[] md; using (var s = MD5.Create()) md = s.ComputeHash(d); var v = new uint[] { (uint)t.Id, (uint)(t.Id >> 32), (uint)d.Length, (uint)full, U(md, 0), U(md, 4), U(md, 8), U(md, 12) };
        var o = new byte[32 + d.Length]; for (int i = 0; i < 8; i++) BitConverter.GetBytes(v[i] ^ T[E[i]]).CopyTo(o, 4 * i); var e = (byte[])d.Clone(); Crypt(e, (uint)t.Id); e.CopyTo(o, 32); return o;
    }
    static void Pad(MemoryStream m, long size) { while ((size + m.Length) % 1024 != 0) m.WriteByte(0); }

    List<Undo> ReadUndo()
    {
        var l = new List<Undo>(); if (!Installed) return l;
        try
        {
            using (var r = new BinaryReader(File.OpenRead(UndoPath)))
            {
                int n = r.ReadInt32(); for (; n > 0; n--) { var u = new Undo { Path = r.ReadString(), Size = r.ReadInt64(), NewSize = r.ReadInt64() }; var h = r.ReadBytes(20); u.Head = r.ReadBytes(r.ReadInt32()); if (!Hash(u.Head).SequenceEqual(h)) throw new InvalidDataException(); l.Add(u); }
            }
        }
        catch (Exception x) { if (x is IOException && !(x is EndOfStreamException) && !(x is InvalidDataException)) throw; throw new Exception("되돌리기 기록(" + UndoFile + ")이 손상되었습니다. Steam에서 '게임 파일 무결성 검사'를 하고 이 파일을 지운 뒤 다시 시도하세요."); }
        return l;
    }
    void WriteUndo(List<Undo> l)
    {
        var m = new MemoryStream(); var w = new BinaryWriter(m); w.Write(l.Count);
        foreach (var u in l) { w.Write(u.Path); w.Write(u.Size); w.Write(u.NewSize); w.Write(Hash(u.Head)); w.Write(u.Head.Length); w.Write(u.Head); }
        w.Flush(); using (var f = new FileStream(UndoPath, FileMode.Create, FileAccess.Write)) { m.WriteTo(f); f.Flush(true); }
    }
    // 목차를 먼저 되돌리고 덧붙인 부분을 잘라낸다. 설치 뒤 Steam이 파일을 바꿨으면(길이가 다르면) 건드리지 않는다
    static bool Revert(string p, Undo u)
    {
        using (var f = new FileStream(p, FileMode.Open, FileAccess.ReadWrite, FileShare.None))
        {
            var now = Need(f, 0, u.Head.Length); bool same = now.SequenceEqual(u.Head);
            if (f.Length == u.Size) return same;                    // 이미 원본이거나 다른 파일
            if (f.Length < u.Size || f.Length > u.NewSize || !same && f.Length != u.NewSize) return false;
            if (!same) { f.Position = 0; f.Write(u.Head, 0, u.Head.Length); f.Flush(true); }
            f.SetLength(u.Size); return true;
        }
    }

    public void Install()
    {
        log("패치 데이터를 읽는 중...", 3); var dats = Load(); var old = ReadUndo().ToDictionary(u => u.Path); var pool = new MemoryStream(); var undo = new List<Undo>(); var tails = new List<MemoryStream>(); var heads = new List<byte[]>(); int c = 0; long grow = 0;
        foreach (var d in dats)
        {
            if (!File.Exists(At(d.Path))) throw new Exception("게임 파일이 없습니다: " + d.Path);
            using (var f = new FileStream(At(d.Path), FileMode.Open, FileAccess.Read, FileShare.Read))
            {
                var head = Need(f, 0, d.Head); Undo u; bool ours = old.TryGetValue(d.Path, out u) && u.Size == d.Size && f.Length >= u.Size && f.Length <= u.NewSize; if (ours) head = u.Head;   // 이미 설치된 파일은 원래 목차로 읽는다
                if (!ours && f.Length != d.Size || !Hash(head).SequenceEqual(d.Sha)) throw new Exception("이 패치가 지원하는 게임 버전(Steam판 1.15)이 아니거나 고쳐진 파일입니다: " + d.Path + "\nSteam에서 '게임 파일 무결성 검사'를 한 뒤 다시 시도하세요. 파일은 변경하지 않았습니다.");
                var h = (byte[])head.Clone(); var tail = new MemoryStream(); Pad(tail, d.Size);
                foreach (var t in d.Items)
                {
                    var a = Read(f, head, t); if (!Hash(a).SequenceEqual(t.Src)) throw new Exception("고쳐진 게임 파일입니다: " + d.Path + "\nSteam에서 '게임 파일 무결성 검사'를 한 뒤 다시 시도하세요. 파일은 변경하지 않았습니다.");
                    var b = Apply(a, t, pool); if (!Hash(b).SequenceEqual(t.Dst)) throw new Exception("패치 데이터가 손상되었습니다. 다시 내려받으세요. 파일은 변경하지 않았습니다.");
                    Pad(tail, d.Size); long at = d.Size + tail.Length; int p = 32 + 8 * t.Index + 4; uint m = Mask(t.Index, 1); BitConverter.GetBytes(((uint)(at >> 10) << 8 | (U(head, p) ^ m) & 255) ^ m).CopyTo(h, p);
                    var e = Entry(t, b); tail.Write(e, 0, e.Length);
                }
                Pad(tail, d.Size); BitConverter.GetBytes((uint)((d.Size + tail.Length) >> 10) ^ T[3]).CopyTo(h, 16);
                undo.Add(new Undo { Path = d.Path, Size = d.Size, NewSize = d.Size + tail.Length, Head = head }); heads.Add(h); tails.Add(tail); grow += tail.Length;
            }
            log("한국어 파일을 만드는 중... " + (++c) + "/" + dats.Count, 5 + c * 60 / dats.Count);
        }
        var drive = new DriveInfo(Path.GetPathRoot(Path.GetFullPath(game))); if (drive.AvailableFreeSpace < grow + (8 << 20)) throw new Exception("디스크 공간이 모자랍니다. " + (grow >> 20) + "MB가 필요합니다. 파일은 변경하지 않았습니다.");
        foreach (var d in dats) { Undo u; if (old.TryGetValue(d.Path, out u) && !Revert(At(d.Path), u)) throw new Exception("이전 설치를 되돌리지 못했습니다: " + d.Path); }
        WriteUndo(undo);                                            // 파일을 바꾸기 전에 되돌릴 기록부터 저장
        for (int i = 0; i < undo.Count; i++)
        {
            using (var f = new FileStream(At(undo[i].Path), FileMode.Open, FileAccess.ReadWrite, FileShare.None))
            { f.Position = undo[i].Size; tails[i].WriteTo(f); f.Flush(true); f.Position = 0; f.Write(heads[i], 0, heads[i].Length); }   // 덧붙이기가 끝난 다음에 목차를 바꾼다
            log("파일을 설치하는 중... " + (i + 1) + "/" + undo.Count, 65 + (i + 1) * 35 / undo.Count);
        }
        log("설치 완료", 100);
    }
    public void Restore()
    {
        if (!Installed) throw new Exception("패치가 설치되지 않은 상태라 복원할 것이 없습니다.");
        var all = ReadUndo(); var other = new List<string>(); int c = 0;
        foreach (var u in all) { if (File.Exists(At(u.Path)) && !Revert(At(u.Path), u)) other.Add(u.Path); log("복원하는 중... " + (++c) + "/" + all.Count, c * 95 / all.Count); }
        File.Delete(UndoPath); log("설치 전 상태로 복원했습니다", 100);
        if (other.Count > 0) throw new Exception("설치한 뒤에 내용이 바뀐 파일은 건드리지 않았습니다. Steam에서 '게임 파일 무결성 검사'를 하면 원본이 됩니다:\n" + string.Join("\n", other));
    }
}

class Win : Form
{
    const string Folder = "MGS_TPP";
    readonly TextBox path = new TextBox(); readonly Label state = new Label(); readonly ProgressBar bar = new ProgressBar();
    readonly Button install = new Button(), restore = new Button(), browse = new Button();

    static string Find()
    {
        for (var d = new DirectoryInfo(AppDomain.CurrentDomain.BaseDirectory); d != null; d = d.Parent) if (Patch.Valid(d.FullName)) return d.FullName; // 게임 폴더 안에 압축을 푼 경우
        var steam = new List<string>();
        foreach (var k in new[] { new[] { @"HKEY_CURRENT_USER\Software\Valve\Steam", "SteamPath" }, new[] { @"HKEY_LOCAL_MACHINE\SOFTWARE\WOW6432Node\Valve\Steam", "InstallPath" } })
        { var v = Registry.GetValue(k[0], k[1], null) as string; if (v != null) steam.Add(v.Replace('/', '\\')); }
        foreach (var s in steam.ToArray())
        {
            string f = Path.Combine(s, "steamapps\\libraryfolders.vdf");
            if (File.Exists(f)) foreach (Match m in Regex.Matches(File.ReadAllText(f), "\"path\"\\s+\"([^\"]+)\"")) steam.Add(m.Groups[1].Value.Replace("\\\\", "\\"));
        }
        return steam.Select(s => Path.Combine(s, "steamapps\\common", Folder)).FirstOrDefault(Patch.Valid) ?? "";
    }
    void Check()
    {
        bool ok = Patch.Valid(path.Text.Trim());
        state.ForeColor = ok ? Color.FromArgb(20, 110, 60) : Color.FromArgb(180, 50, 20);
        state.Text = ok ? "게임을 찾았습니다. '한국어 패치 설치'를 누르세요." : "게임을 찾지 못했습니다. '찾기...'로 " + Folder + " 폴더를 지정하세요.";
    }
    public Win()
    {
        Text = "METAL GEAR SOLID V: THE PHANTOM PAIN 한국어 패치 1.1"; AutoScaleMode = AutoScaleMode.None; Font = new Font("맑은 고딕", 15f, FontStyle.Regular, GraphicsUnit.Pixel);
        ClientSize = new Size(660, 250); FormBorderStyle = FormBorderStyle.FixedDialog; MaximizeBox = false; StartPosition = FormStartPosition.CenterScreen;
        var a = new Label { Text = "게임 설치 폴더", Location = new Point(16, 14), AutoSize = true };
        path.SetBounds(16, 40, 540, 26); path.Text = Find(); browse.Text = "찾기..."; browse.SetBounds(564, 39, 80, 28);
        var b = new Label { Text = "설치한 뒤 게임을 실행하면 바로 한국어로 나옵니다.\n게임 언어가 영어나 일본어일 때 나옵니다. 다른 언어는 그대로입니다.", Location = new Point(16, 76), Size = new Size(628, 48) };
        state.SetBounds(16, 128, 628, 24); bar.SetBounds(16, 156, 628, 18);
        install.Text = "한국어 패치 설치"; install.SetBounds(16, 192, 310, 42); restore.Text = "원본으로 복원"; restore.SetBounds(334, 192, 310, 42);
        Controls.AddRange(new Control[] { a, path, browse, b, state, bar, install, restore });
        path.TextChanged += (s, e) => Check(); Check();
        browse.Click += (s, e) => { using (var d = new FolderBrowserDialog { Description = Folder + " 폴더를 선택하세요" }) if (d.ShowDialog(this) == DialogResult.OK) path.Text = d.SelectedPath; };
        install.Click += (s, e) => Go(p => p.Install(), "설치가 끝났습니다.\n\nSteam에서 게임을 실행하면 한국어로 나옵니다.");
        restore.Click += (s, e) => Go(p => p.Restore(), "설치 전 상태로 복원했습니다.");
    }
    protected override void OnShown(EventArgs e) { base.OnShown(e); install.Select(); }
    async void Go(Action<Patch> job, string done)
    {
        string g = path.Text.Trim(), error = null;
        if (!Patch.Valid(g)) { MessageBox.Show(this, Folder + " 폴더가 아닙니다.", Text); return; }
        if (Patch.Running()) { MessageBox.Show(this, "게임을 종료한 뒤 다시 시도하세요.", Text); return; }
        install.Enabled = restore.Enabled = browse.Enabled = false; state.ForeColor = SystemColors.ControlText;
        Action<string, int> log = (m, v) => BeginInvoke((Action)(() => { state.Text = m; bar.Value = v; }));
        try { await Task.Run(() => job(new Patch(g, log))); }
        catch (UnauthorizedAccessException) { error = "파일에 쓸 권한이 없습니다. 이 프로그램을 우클릭하고 '관리자 권한으로 실행'을 누르세요."; }
        catch (Exception x) { error = x.Message; }
        install.Enabled = restore.Enabled = browse.Enabled = true; if (error != null) state.Text = "완료하지 못했습니다.";
        MessageBox.Show(this, error ?? done, Text, MessageBoxButtons.OK, error == null ? MessageBoxIcon.Information : MessageBoxIcon.Error);
    }
    [STAThread]
    static int Main(string[] v)
    {
        if (v.Length == 2 && (v[0] == "/install" || v[0] == "/restore"))
        {
            try { if (!Patch.Valid(v[1])) return 2; if (Patch.Running()) return 3; var p = new Patch(v[1], (m, x) => { }); if (v[0] == "/install") p.Install(); else p.Restore(); return 0; }
            catch (Exception x) { File.WriteAllText(Path.Combine(Path.GetTempPath(), "mgsv_ko_error.txt"), x.ToString()); return 1; }
        }
        Application.EnableVisualStyles(); Application.Run(new Win()); return 0;
    }
}
