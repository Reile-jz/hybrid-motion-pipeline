param(
  [string]$Project = "planova-launch",
  [ValidateSet("auto", "hyperframes", "blender")]
  [string]$Renderer = "auto",
  [ValidateSet("auto", "cpu", "l4", "t4", "a100")]
  [string]$Compute = "auto",
  [string]$Crf = "20",
  [ValidateSet(24, 30, 60)]
  [int]$Fps = 60,
  [ValidateSet("none", "muxed")]
  [string]$AudioMode = "none",
  [string]$BlenderScript = "",
  [ValidateSet("mp4", "png_seq")]
  [string]$BlenderOutput = "mp4",
  [string]$Gpu = "",
  [string]$DriveRoot = "G:\My Drive\Motion Design Renders",
  [switch]$DryRun
)

$ErrorActionPreference = "Stop"

if ($Project -notmatch '^[a-z0-9_][a-z0-9_-]*$') {
  throw "Invalid -Project slug: '$Project'"
}
if ($Crf -notmatch '^[0-9]+$') {
  throw "Invalid -Crf value: '$Crf'"
}

$EffectiveCompute = $Compute
if ($Gpu -and $EffectiveCompute -eq "auto") {
  $GpuNorm = $Gpu.Trim().ToLower()
  if ($GpuNorm -notin @("cpu", "l4", "t4", "a100")) {
    throw "Invalid legacy -Gpu value: '$Gpu' (expected cpu|l4|t4|a100)"
  }
  $EffectiveCompute = $GpuNorm
}

$Workspace = Split-Path -Parent $PSScriptRoot
$ProjDir = Join-Path $Workspace "projects\$Project"
if (-not (Test-Path $ProjDir)) {
  throw "Project directory not found: $ProjDir"
}

$IndexHtml = Join-Path $ProjDir "index.html"
$DefaultBlenderScript = Join-Path $ProjDir "src\render_blender.py"

$EffectiveRenderer = $Renderer
if ($EffectiveRenderer -eq "auto") {
  if (Test-Path $IndexHtml) {
    $EffectiveRenderer = "hyperframes"
  } elseif ($BlenderScript -or (Test-Path $DefaultBlenderScript)) {
    $EffectiveRenderer = "blender"
  } else {
    throw "Could not detect renderer in $ProjDir (expected index.html or src\render_blender.py)"
  }
}

$RelBlenderScript = ""
if ($EffectiveRenderer -eq "hyperframes" -and -not (Test-Path $IndexHtml)) {
  throw "Missing HyperFrames entry: $IndexHtml"
}
if ($EffectiveRenderer -eq "blender") {
  if ($BlenderScript) {
    $Candidate = if ([System.IO.Path]::IsPathRooted($BlenderScript)) { $BlenderScript } else { Join-Path $ProjDir $BlenderScript }
    if (-not (Test-Path $Candidate)) {
      throw "Missing Blender script: $Candidate"
    }
    $RelBlenderScript = $Candidate.Substring($ProjDir.Length).TrimStart('\', '/').Replace('\', '/')
  } elseif (Test-Path $DefaultBlenderScript) {
    $RelBlenderScript = "src/render_blender.py"
  } else {
    throw "Missing Blender script in $ProjDir (expected src\render_blender.py or -BlenderScript)"
  }
}

# Detect Three.js / WebGL usage for automatic L4 routing & mandatory GPU preflight
$HasThreeJs = $false
if ($EffectiveRenderer -eq "hyperframes") {
  $ScanTargets = @()
  if (Test-Path $IndexHtml) { $ScanTargets += Get-Item $IndexHtml }
  foreach ($sub in @("scenes", "src")) {
    $subPath = Join-Path $ProjDir $sub
    if (Test-Path $subPath) {
      $ScanTargets += Get-ChildItem $subPath -Recurse -File -Include *.html,*.js,*.mjs,*.ts
    }
  }
  foreach ($file in $ScanTargets) {
    if (Select-String -Path $file.FullName -Pattern 'THREE\.|three\.module|webgl' -Quiet -ErrorAction SilentlyContinue) {
      $HasThreeJs = $true
      break
    }
  }
}

if ($EffectiveCompute -eq "auto") {
  if ($EffectiveRenderer -eq "blender" -or $HasThreeJs) {
    $EffectiveCompute = "l4"
  } else {
    $EffectiveCompute = "cpu"
  }
}

$ExpectGpu = if ($EffectiveCompute -ne "cpu" -and ($EffectiveRenderer -eq "blender" -or $HasThreeJs)) { "1" } else { "0" }
$ColabGpuFlag = switch ($EffectiveCompute) {
  "l4"   { "L4" }
  "t4"   { "T4" }
  "a100" { "A100" }
  default { "" }
}

if ($EffectiveRenderer -eq "blender" -and $EffectiveCompute -ne "cpu" -and $RelBlenderScript) {
  $BlenderCheckPath = Join-Path $ProjDir ($RelBlenderScript.Replace('/', '\'))
  if (Test-Path $BlenderCheckPath) {
    if (Select-String -Path $BlenderCheckPath -Pattern 'OPENIMAGEDENOISE' -Quiet -ErrorAction SilentlyContinue) {
      Write-Output "WARN: Blender GPU script ($RelBlenderScript) sets OPENIMAGEDENOISE (slow on 2-vCPU Colab). Prefer use_denoising = False + 64 adaptive GPU samples."
    }
    if (Select-String -Path $BlenderCheckPath -Pattern 'use_denoising\s*=\s*True|denoiser\s*=\s*[''"]OPTIX[''"]' -Quiet -ErrorAction SilentlyContinue) {
      Write-Output "WARN: Blender GPU script ($RelBlenderScript) enables denoising/OPTIX denoiser (Colab lacks /usr/share/nvidia/nvoptix.bin). Prefer use_denoising = False + 64 adaptive GPU samples."
    }
  }
}

$Stamp = Get-Date -Format "yyyy-MM-dd_HHmmss"
$Session = "md-$Project"
$StageDir = Join-Path $env:TEMP "motion-stage-$Project-$Stamp"
$OutDriveDir = Join-Path $DriveRoot "$Project\$Stamp"
$BundlePath = Join-Path $env:TEMP "motion-$Project-$Stamp.tar.gz"
$RemotePy = Join-Path $env:TEMP "motion-remote-$Stamp.py"

$TarExcludes = @(
  "--exclude=projects/$Project/input",
  "--exclude=*.mov",
  "--exclude=*.pyc",
  "--exclude=__pycache__",
  "--exclude=node_modules",
  "--exclude=projects/$Project/STORYBOARD",
  "--exclude=projects/$Project/out",
  "--exclude=projects/$Project/refs",
  "--exclude=projects/$Project/artifacts"
)
if ($AudioMode -eq "none") {
  $TarExcludes += "--exclude=projects/$Project/audio"
}

$TarArgs = @("-czf", $BundlePath, "-C", $Workspace) + $TarExcludes + @(
  "projects/$Project",
  "tools",
  ".agents/skills/cinetic-studio/scripts/tempo.py",
  ".agents/skills/cinetic-studio/scripts/study.py"
)

& tar.exe @TarArgs
if ($LASTEXITCODE -ne 0) {
  throw "tar.exe failed with exit code $LASTEXITCODE"
}
$BundleMB = [math]::Round((Get-Item $BundlePath).Length / 1MB, 2)

if ($DryRun) {
  Write-Output "DRY_RUN=OK"
  Write-Output "PROJECT=$Project RENDERER=$EffectiveRenderer COMPUTE=$EffectiveCompute EXPECT_GPU=$ExpectGpu THREEJS_DETECTED=$HasThreeJs FPS=$Fps CRF=$Crf AUDIO_MODE=$AudioMode BLENDER_OUTPUT=$BlenderOutput"
  Write-Output "BUNDLE=$BundlePath ($BundleMB MB)"
  Write-Output "STAGE_DIR=$StageDir"
  Write-Output "DRIVE_DEST=$OutDriveDir"
  Write-Output "ARCHIVE_ENTRIES:"
  & tar.exe -tzf $BundlePath | Select-Object -First 40
  Remove-Item $BundlePath -Force -ErrorAction SilentlyContinue
  exit 0
}

$RemoteCode = @'
import json, os, re, shutil, subprocess, sys, tarfile, time, urllib.request
from fractions import Fraction
from pathlib import Path

LOG = "/tmp/colab-render.log"
WORK = Path("/content/motion-work")
BUNDLE = Path("/content/motion-bundle.tar.gz")
PROJECT = os.environ["PROJECT"]
PROJ = f"projects/{PROJECT}"
RENDERER = os.environ.get("RENDERER", "hyperframes")
COMPUTE = os.environ.get("COMPUTE", "cpu")
CRF = os.environ.get("CRF", "20")
FPS = int(os.environ.get("FPS", "60"))
AUDIO_MODE = os.environ.get("AUDIO_MODE", "none")
BLENDER_SCRIPT = os.environ.get("BLENDER_SCRIPT", "src/render_blender.py")
BLENDER_OUTPUT = os.environ.get("BLENDER_OUTPUT", "mp4")
EXPECT_GPU = os.environ.get("EXPECT_GPU", "0") == "1"

def run_q(cmd, cwd=None, label="step", stall_s=240, heartbeat_s=15):
    t0 = time.monotonic()
    with open(LOG, "a", encoding="utf-8") as lf:
        lf.write(f"\n=== {label} ===\n")
        lf.flush()
        proc = subprocess.Popen(cmd, shell=isinstance(cmd, str), cwd=cwd, stdout=lf, stderr=subprocess.STDOUT)
        last_size = Path(LOG).stat().st_size if Path(LOG).exists() else 0
        last_growth = t0
        last_beat = t0
        while proc.poll() is None:
            time.sleep(1.0)
            now = time.monotonic()
            cur_size = Path(LOG).stat().st_size if Path(LOG).exists() else 0
            if cur_size > last_size:
                last_size = cur_size
                last_growth = now
            if now - last_beat >= heartbeat_s:
                last_beat = now
                lines = [ln.strip() for ln in Path(LOG).read_text(encoding="utf-8", errors="replace").splitlines() if ln.strip()]
                tail_line = lines[-1][-140:] if lines else "(waiting...)"
                print(f"[{label} +{int(now - t0)}s] {tail_line}", flush=True)
            if now - last_growth >= stall_s:
                proc.terminate()
                try:
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    proc.kill()
                tail = Path(LOG).read_text(encoding="utf-8", errors="replace").splitlines()[-30:]
                print(f"STALL_TIMEOUT [{label}] no log growth for {stall_s}s\n" + "\n".join(tail), flush=True)
                sys.exit(124)
    if proc.returncode != 0:
        tail = Path(LOG).read_text(encoding="utf-8", errors="replace").splitlines()[-40:]
        print(f"FAIL [{label}] (exit {proc.returncode}):\n" + "\n".join(tail), flush=True)
        sys.exit(proc.returncode)
    print(f"[{label}] OK ({int(time.monotonic() - t0)}s)", flush=True)

def ensure_hyperframes_deps():
    marker = Path("/content/.hyperframes_deps_ok")
    if marker.exists():
        return
    gpu_pkg = "libvulkan1 " if EXPECT_GPU else ""
    run_q(
        "DEBIAN_FRONTEND=noninteractive apt-get update -qq && "
        "DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends "
        "ffmpeg curl ca-certificates fonts-liberation fonts-dejavu-core "
        "libnspr4 libnss3 libatk1.0-0 libatk-bridge2.0-0 libcups2 libdrm2 "
        "libxkbcommon0 libxcomposite1 libxdamage1 libxfixes3 libxrandr2 libgbm1 "
        f"libpango-1.0-0 libcairo2 {gpu_pkg}&& "
        "(DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends libasound2t64 || "
        "DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends libasound2) && "
        "python3 -m pip install -q numpy opencv-python-headless",
        label="install_base_deps",
        stall_s=300,
    )
    need_node = True
    if shutil.which("node"):
        ver = subprocess.check_output(["node", "-v"], text=True).strip().lstrip("v")
        if int(ver.split(".")[0]) >= 22:
            need_node = False
    if need_node:
        run_q(
            "curl -fsSL https://deb.nodesource.com/setup_24.x | bash - && "
            "DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends nodejs",
            label="install_node24",
            stall_s=300,
        )
    run_q("npx --yes hyperframes browser ensure", label="install_hf_browser", stall_s=300)
    marker.write_text("ok\n")

def run_webgl_gpu_preflight():
    # Mandatory non-SwiftShader preflight for Three.js/WebGL GPU runs
    run_q(
        "python3 -m pip install -q playwright && python3 -c \"import playwright\" ",
        label="preflight_pw_check",
        stall_s=180,
    )
    probe_py = r'''
import glob, json, os, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

# Prefer hyperframes cached Chromium binary (files only, never directories!)
candidates = []
for root in [Path("/root/.cache"), Path("/content"), Path("/home")]:
    if root.exists():
        for pat in ["**/chrome-headless-shell", "**/chrome"]:
            candidates.extend(sorted(p for p in root.glob(pat) if p.is_file() and os.access(p, os.X_OK)))
exec_path = str(candidates[-1]) if candidates else None

base_args = [
    "--no-sandbox",
    "--disable-dev-shm-usage",
    "--ignore-gpu-blocklist",
    "--enable-webgl",
]
profiles = [
    ("vulkan", ["--use-gl=angle", "--use-angle=vulkan", "--enable-features=Vulkan"]),
    ("gl-egl", ["--use-gl=angle", "--use-angle=gl-egl"]),
]

info = {"ok": False, "renderer": "NO_PROBE", "vendor": "", "profile": ""}
with sync_playwright() as p:
    if not exec_path:
        import subprocess
        subprocess.run(["python3", "-m", "playwright", "install", "chromium"], check=True)
    for prof_name, prof_args in profiles:
        kw = {"headless": True, "args": base_args + prof_args}
        if exec_path:
            kw["executable_path"] = exec_path
        browser = p.chromium.launch(**kw)
        try:
            page = browser.new_page()
            cur = page.evaluate("""() => {
                const c = document.createElement('canvas');
                const gl = c.getContext('webgl2') || c.getContext('webgl');
                if (!gl) return { ok: false, renderer: 'NO_WEBGL', vendor: '' };
                const ext = gl.getExtension('WEBGL_debug_renderer_info');
                const renderer = ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER);
                const vendor = ext ? gl.getParameter(ext.UNMASKED_VENDOR_WEBGL) : gl.getParameter(gl.VENDOR);
                return { ok: true, renderer: String(renderer || ''), vendor: String(vendor || '') };
            }""")
            cur["profile"] = prof_name
            cur["binary"] = exec_path or "playwright-default"
            print(f"WEBGL_PROBE[{prof_name}]=" + json.dumps(cur), flush=True)
            info = cur
            rl = cur.get("renderer", "").lower()
            if cur.get("ok") and "nvidia" in rl and "swiftshader" not in rl and "llvmpipe" not in rl:
                break
        finally:
            browser.close()

print("WEBGL_PREFLIGHT=" + json.dumps(info), flush=True)
r_low = info.get("renderer", "").lower()
if not info.get("ok") or "swiftshader" in r_low or "llvmpipe" in r_low or "nvidia" not in r_low:
    print(f"PREFLIGHT_FAIL: GPU WebGL requires NVIDIA; got {info.get('renderer')!r}. Aborting to avoid CU/hr waste.", flush=True)
    sys.exit(2)
print("PREFLIGHT_OK: NVIDIA hardware WebGL confirmed.", flush=True)
'''
    preflight_path = Path("/tmp/webgl_preflight.py")
    preflight_path.write_text(probe_py, encoding="utf-8")
    run_q(["python3", str(preflight_path)], cwd=WORK, label="webgl_gpu_preflight", stall_s=180)
    for ln in Path(LOG).read_text(encoding="utf-8", errors="replace").splitlines():
        if ln.startswith(("WEBGL_PREFLIGHT=", "PREFLIGHT_OK:", "PREFLIGHT_FAIL:")):
            print(ln, flush=True)

def ensure_blender_51():
    b_dir = Path("/content/blender-5.1")
    b_bin = b_dir / "blender"
    if b_bin.exists():
        return str(b_bin)
    run_q(
        "DEBIAN_FRONTEND=noninteractive apt-get update -qq && "
        "DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends "
        "ffmpeg xz-utils curl libegl1 libgl1 libxi6 libxrender1 libxkbcommon0 libsm6 libice6 "
        "libxfixes3 libxxf86vm1 libgomp1",
        label="install_blender_deps",
        stall_s=300,
    )
    # Resolve latest Blender 5.1.x Linux tarball from official release index
    index_url = "https://download.blender.org/release/Blender5.1/"
    tar_url = f"{index_url}blender-5.1.0-linux-x64.tar.xz"
    try:
        html = urllib.request.urlopen(index_url, timeout=20).read().decode("utf-8", errors="replace")
        matches = sorted(set(re.findall(r"blender-5\.1\.\d+-linux-x64\.tar\.xz", html)))
        if matches:
            tar_url = index_url + matches[-1]
    except Exception as e:
        print(f"WARN: release index lookup failed ({e}); using {tar_url}", flush=True)
    tar_path = "/tmp/blender-5.1-linux-x64.tar.xz"
    run_q(
        f"curl -fSL '{tar_url}' -o '{tar_path}' && "
        f"rm -rf '{b_dir}' && mkdir -p '{b_dir}' && "
        f"tar -xf '{tar_path}' -C '{b_dir}' --strip-components=1 && "
        f"rm -f '{tar_path}' && '{b_bin}' --version",
        label="install_blender_51",
        stall_s=600,
    )
    return str(b_bin)

open(LOG, "w").close()

if WORK.exists():
    shutil.rmtree(WORK)
WORK.mkdir(parents=True)
with tarfile.open(BUNDLE, "r:gz") as tf:
    tf.extractall(WORK)

art = WORK / "artifacts"
art.mkdir(parents=True, exist_ok=True)
mp4 = art / f"{PROJECT}-video.mp4"
qa = art / "qa-strip.png"

if RENDERER == "hyperframes":
    ensure_hyperframes_deps()
    if EXPECT_GPU:
        run_webgl_gpu_preflight()
    proj_dir = WORK / PROJ
    hf_check_out = art / "hf-check.json"
    with open(LOG, "a", encoding="utf-8") as lf:
        lf.write("\n=== hf_check ===\n")
        lf.flush()
        rc = subprocess.run(
            ["npx", "--yes", "hyperframes", "check", "--json"],
            cwd=proj_dir,
            stdout=open(hf_check_out, "w", encoding="utf-8"),
            stderr=lf,
        )
    if rc.returncode != 0:
        raw_txt = hf_check_out.read_text(encoding="utf-8", errors="replace")
        summary_lines = []
        try:
            data = json.loads(raw_txt)
            if data.get("error"):
                summary_lines.append(f"top_error={data['error']}")
            for k, v in data.items():
                if isinstance(v, dict) and (v.get("ok") is False or v.get("errorCount", 0) > 0):
                    summary_lines.append(f"[{k}] ok={v.get('ok')} errors={v.get('errorCount')} findings={json.dumps(v.get('findings', []))[:2000]}")
        except Exception as e:
            summary_lines.append(f"json_parse_err={e} raw_head={raw_txt[:1500]}")
        if not summary_lines:
            summary_lines.append(raw_txt[:2000])
        tail = Path(LOG).read_text(encoding="utf-8", errors="replace").splitlines()[-30:]
        print(f"FAIL [hf_check] (exit {rc.returncode}):\n" + "\n".join(summary_lines) + "\n---\n" + "\n".join(tail), flush=True)
        sys.exit(rc.returncode)
    print("[hf_check] OK", flush=True)

    # Single-pass HyperFrames encode using --crf directly (no redundant second libx264 pass)
    hf_quality = "delivery" if int(CRF) < 20 else "standard"
    hf_render_cmd = [
        "npx", "--yes", "hyperframes", "render",
        "--quality", hf_quality,
        "--crf", str(CRF),
        "-f", str(FPS),
        "--browser-gpu" if EXPECT_GPU else "--no-browser-gpu",
        "-o", str(mp4),
    ]
    run_q(
        hf_render_cmd,
        cwd=proj_dir,
        label=f"hf_render_crf{CRF}_fps{FPS}",
        stall_s=240,
    )

    dur_raw = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp4)],
        text=True,
    ).strip())
    fps_tile = f"{8.0 / max(dur_raw, 0.1):.6f}"
    run_q(
        ["ffmpeg", "-y", "-v", "error", "-i", str(mp4), "-vf", f"fps={fps_tile},scale=480:-1,tile=4x2", "-frames:v", "1", str(qa)],
        cwd=WORK,
        label="qa_strip",
    )

elif RENDERER == "blender":
    blender_bin = ensure_blender_51()
    proj_dir = WORK / PROJ
    script_path = proj_dir / BLENDER_SCRIPT
    if not script_path.exists():
        raise FileNotFoundError(f"Blender script not found: {script_path}")
    plates_dir = art / "plates"
    plates_dir.mkdir(parents=True, exist_ok=True)

    boot_py = Path("/tmp/blender_cycles_boot.py")
    boot_code = f'''
import runpy, sys, bpy

scene = bpy.context.scene
scene.render.engine = "CYCLES"
prefs = bpy.context.preferences.addons["cycles"].preferences
chosen = None
for dev_type in ("OPTIX", "CUDA"):
    try:
        prefs.compute_device_type = dev_type
        prefs.get_devices()
        gpu_devs = [d for d in prefs.devices if d.type == dev_type]
        if gpu_devs:
            for d in prefs.devices:
                d.use = (d.type == dev_type)
            chosen = dev_type
            break
    except Exception:
        pass
if not chosen:
    raise RuntimeError("No OPTIX/CUDA GPU device available for Blender Cycles headless.")
scene.cycles.device = "GPU"
scene.render.fps = {FPS}
print(f"BLENDER_CYCLES_BACKEND={{chosen}}", flush=True)

script = {str(script_path)!r}
runpy.run_path(script, run_name="__main__")

# Hard guard: never allow headless EEVEE fallback
if bpy.context.scene.render.engine != "CYCLES":
    raise RuntimeError(f"Forbidden headless render engine: {{bpy.context.scene.render.engine!r}} (CYCLES required)")
'''
    boot_py.write_text(boot_code, encoding="utf-8")
    run_q(
        [blender_bin, "-b", "--python-exit-code", "1", "--python", str(boot_py), "--", "--out-dir", str(plates_dir), "--fps", str(FPS)],
        cwd=proj_dir,
        label="blender_cycles_render",
        stall_s=600,
    )
    for ln in Path(LOG).read_text(encoding="utf-8", errors="replace").splitlines():
        if "BLENDER_CYCLES_BACKEND=" in ln or "BLENDER_GPU_DEVICES=" in ln:
            print(ln.strip(), flush=True)
    pngs = sorted(plates_dir.glob("*.png"))
    manifest = {
        "project": PROJECT,
        "renderer": "blender-5.1-cycles",
        "compute": COMPUTE,
        "fps": FPS,
        "output_mode": BLENDER_OUTPUT,
        "plate_count": len(pngs),
    }
    if BLENDER_OUTPUT == "png_seq":
        if not pngs:
            raise RuntimeError(f"No PNG plates generated in {plates_dir}")
        plates_tar = art / "plates.tar.gz"
        with tarfile.open(plates_tar, "w:gz") as tf:
            for p in pngs:
                tf.add(p, arcname=p.name)
        manifest["archive_bytes"] = plates_tar.stat().st_size
        (art / "blender-manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        print(f"blender_plates={len(pngs)} bytes={plates_tar.stat().st_size}")
        print("MOTION_RENDER_OK")
        sys.exit(0)
    else:
        existing_mp4s = sorted(plates_dir.glob("*.mp4"))
        if existing_mp4s:
            shutil.copy2(existing_mp4s[0], mp4)
        elif pngs:
            run_q(
                [
                    "ffmpeg", "-y", "-v", "error",
                    "-framerate", str(FPS),
                    "-pattern_type", "glob", "-i", str(plates_dir / "*.png"),
                    "-c:v", "libx264", "-crf", CRF, "-preset", "medium",
                    "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                    str(mp4),
                ],
                cwd=WORK,
                label="blender_encode_mp4",
            )
        else:
            raise RuntimeError(f"No PNG or MP4 output generated in {plates_dir}")
        dur_raw = float(subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp4)],
            text=True,
        ).strip())
        fps_tile = f"{8.0 / max(dur_raw, 0.1):.6f}"
        run_q(
            ["ffmpeg", "-y", "-v", "error", "-i", str(mp4), "-vf", f"fps={fps_tile},scale=480:-1,tile=4x2", "-frames:v", "1", str(qa)],
            cwd=WORK,
            label="qa_strip",
        )
        manifest["mp4_bytes"] = mp4.stat().st_size
        (art / "blender-manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

else:
    raise RuntimeError(f"Unsupported renderer: {RENDERER!r} (expected hyperframes or blender)")

probe_raw = subprocess.check_output(
    ["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(mp4)],
    text=True,
)
(art / "probe.json").write_text(probe_raw, encoding="utf-8")
p = json.loads(probe_raw)
v = [s for s in p["streams"] if s["codec_type"] == "video"][0]
w, h = int(v["width"]), int(v["height"])
fps_val = Fraction(v["r_frame_rate"])
dur = float(p["format"]["duration"])
pix = v.get("pix_fmt")
if RENDERER == "blender":
    assert w > 0 and h > 0 and pix == "yuv420p", f"spec mismatch: {w}x{h} {fps_val} {pix}"
else:
    assert w == 1920 and h == 1080 and fps_val in (30, 60) and pix == "yuv420p", f"spec mismatch: {w}x{h} {fps_val} {pix}"

if RENDERER == "hyperframes":
    try:
        tempo_out = subprocess.check_output(
            ["python3", ".agents/skills/cinetic-studio/scripts/tempo.py", str(mp4), "--tail", "1", "--out", str(art / "pace.json")],
            cwd=WORK,
            stderr=subprocess.STDOUT,
            text=True,
        )
        (art / "tempo.txt").write_text(tempo_out, encoding="utf-8")
    except subprocess.CalledProcessError as e:
        (art / "tempo.txt").write_text(f"TEMPO_WARN (exit {e.returncode}):\n{e.output}", encoding="utf-8")
        (art / "pace.json").write_text("{}", encoding="utf-8")

if AUDIO_MODE == "muxed":
    run_q(["python3", "tools/audit-motion.py", str(mp4)], cwd=WORK, label="audit_motion")

print(f"video={w}x{h} fps={fps_val} dur={dur:.2f}s pix_fmt={pix} bytes={mp4.stat().st_size} qa_bytes={qa.stat().st_size}")
print("MOTION_RENDER_OK")
'@

[System.IO.File]::WriteAllText($RemotePy, $RemoteCode, [System.Text.UTF8Encoding]::new($false))

$NewOk = $false
$MaxNewAttempts = 3
for ($newTry = 1; $newTry -le $MaxNewAttempts; $newTry++) {
  $NewArgs = @("new", "-s", $Session)
  if ($ColabGpuFlag) {
    $NewArgs += @("--gpu", $ColabGpuFlag)
  }
  Write-Output "Starting Colab session $Session (attempt $newTry/$MaxNewAttempts, renderer: $EffectiveRenderer, compute: $EffectiveCompute, fps: $Fps, crf: $Crf, bundle: $BundleMB MB)..."
  $prevEap = $ErrorActionPreference
  $ErrorActionPreference = "Continue"
  try {
    $newOut = (& colab @NewArgs 2>&1 | ForEach-Object { $_.ToString() })
    $newRc = $LASTEXITCODE
  } finally {
    $ErrorActionPreference = $prevEap
  }
  $newOut | ForEach-Object { Write-Output $_ }
  if ($newRc -eq 0) {
    $NewOk = $true
    break
  }
  $newText = $newOut -join "`n"
  if ($EffectiveCompute -eq "l4" -and $newText -match '503|capacity|unavailable') {
    Write-Output "WARN: L4 returned HTTP 503 / capacity unavailable; falling back to T4 GPU..."
    $EffectiveCompute = "t4"
    $ColabGpuFlag = "T4"
    $ExpectGpu = "1"
    if ($newTry -lt $MaxNewAttempts) { Start-Sleep -Seconds (5 * $newTry) }
    continue
  }
  if ($newTry -lt $MaxNewAttempts) {
    Write-Output "WARN: colab new failed (exit $newRc); retrying in $(5 * $newTry)s..."
    Start-Sleep -Seconds (5 * $newTry)
  }
}
if (-not $NewOk) {
  Remove-Item $BundlePath, $RemotePy -Force -ErrorAction SilentlyContinue
  throw "colab new failed after $MaxNewAttempts attempts"
}

try {
  & colab upload -s $Session $BundlePath /content/motion-bundle.tar.gz
  if ($LASTEXITCODE -ne 0) { throw "colab upload failed" }

  & colab exec -s $Session --timeout 0 `
    --env "PROJECT=$Project" `
    --env "RENDERER=$EffectiveRenderer" `
    --env "COMPUTE=$EffectiveCompute" `
    --env "CRF=$Crf" `
    --env "FPS=$Fps" `
    --env "AUDIO_MODE=$AudioMode" `
    --env "BLENDER_SCRIPT=$RelBlenderScript" `
    --env "BLENDER_OUTPUT=$BlenderOutput" `
    --env "EXPECT_GPU=$ExpectGpu" `
    -f $RemotePy
  if ($LASTEXITCODE -ne 0) { throw "colab exec render failed" }

  # Local download staging before copying to Google Drive
  New-Item -ItemType Directory -Force -Path $StageDir | Out-Null
  $Files = @()
  if ($EffectiveRenderer -eq "blender") {
    $Files += "blender-manifest.json"
    if ($BlenderOutput -eq "png_seq") {
      $Files += "plates.tar.gz"
      $PrimaryArtifact = "plates.tar.gz"
    } else {
      $Files += @("$Project-video.mp4", "qa-strip.png", "probe.json")
      $PrimaryArtifact = "$Project-video.mp4"
    }
  } else {
    $Files += @("$Project-video.mp4", "qa-strip.png", "probe.json", "pace.json", "tempo.txt")
    if ($EffectiveRenderer -eq "hyperframes") {
      $Files += "hf-check.json"
    }
    $PrimaryArtifact = "$Project-video.mp4"
  }

  foreach ($f in $Files) {
    $StageFile = Join-Path $StageDir $f
    $dlOk = $false
    for ($dlTry = 1; $dlTry -le 3; $dlTry++) {
      & colab download -s $Session "/content/motion-work/artifacts/$f" $StageFile
      if ($LASTEXITCODE -eq 0 -and (Test-Path $StageFile) -and (Get-Item $StageFile).Length -gt 0) {
        $dlOk = $true
        break
      }
      if ($dlTry -lt 3) {
        Write-Output "WARN: colab download retry $dlTry/3 for $f..."
        Start-Sleep -Seconds (3 * $dlTry)
      }
    }
    if (-not $dlOk) { throw "colab download failed for $f after 3 attempts" }
  }

  $PrimaryPath = Join-Path $StageDir $PrimaryArtifact
  if (-not (Test-Path $PrimaryPath) -or (Get-Item $PrimaryPath).Length -eq 0) {
    throw "Staged artifact missing or empty: $PrimaryPath"
  }

  if (-not (Test-Path $DriveRoot)) {
    New-Item -ItemType Directory -Force -Path $DriveRoot | Out-Null
  }
  New-Item -ItemType Directory -Force -Path $OutDriveDir | Out-Null
  Copy-Item -Path (Join-Path $StageDir "*") -Destination $OutDriveDir -Force
  Write-Output "SAVED=$OutDriveDir"
}
finally {
  $stoppedOk = $false
  for ($attempt = 1; $attempt -le 2; $attempt++) {
    & colab stop -s $Session | Out-Null
    if ($LASTEXITCODE -eq 0) {
      $stoppedOk = $true
      break
    }
    Start-Sleep -Seconds 3
  }
  Remove-Item $BundlePath, $RemotePy -Force -ErrorAction SilentlyContinue
  if (Test-Path $StageDir) {
    Remove-Item $StageDir -Recurse -Force -ErrorAction SilentlyContinue
  }
  if ($stoppedOk) {
    Write-Output "STOPPED=$Session"
  } else {
    Write-Output "STOP_WARN=$Session (verify with 'colab ls')"
  }
}
