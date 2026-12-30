# build_docs.py - poskladá PDF z HTML zdrojov.
#   python docs/build_docs.py
# Verejné poznámky: docs/source/sk -> docs/sk, docs/source/en -> docs/en.  Plány budúcich hodín sú v priečinku ucitel/,
# ktorý nie je na GitHube (.gitignore); keď ho máš, postaví sa aj on.
# Návod (navod_auto) si kód berie priamo z esp32/car a pc/car_tools, takže výpisy v PDF
# sú vždy presne to, čo je v repozitári. Obrázok pohybov kolies počíta mecanum.mix().
# Tlačí Microsoft Edge bez okna (Windows). Inde stačí otvoriť HTML v Chrome a Tlačiť do PDF.
import html
import re
import shutil
import subprocess
import tempfile
import sys
from pathlib import Path

DOCS = Path(__file__).resolve().parent
ROOT = DOCS.parent
PRIVATE = ROOT / "ucitel"
CODE_DIRS = [ROOT / "esp32" / "car", ROOT / "pc" / "car_tools"]
EDGE = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")

SK, EN = DOCS / "sk", DOCS / "en"
PDFS = [  # (kam PDF, priečinok so zdrojom, zdroj, výsledné PDF)
    (SK, DOCS / "source" / "sk", "poznamky_8.html", "08_sonar_a_stepper.pdf"),
    (SK, DOCS / "source" / "sk", "poznamky_9.src.html", "09_sonar_driver_github.pdf"),
    (SK, DOCS / "source" / "sk", "poznamky_10.src.html", "10_vektory_mecanum_enkodery.pdf"),
    (EN, DOCS / "source" / "en", "lesson_01_02_electricity.html", "01_02_electricity_magnetism_vectors.pdf"),
    (EN, DOCS / "source" / "en", "lesson_01_02_short_notes.html", "01_02_electricity_short_notes.pdf"),
    (EN, DOCS / "source" / "en", "lesson_03_notes.html", "03_esp32_micropython_notes.pdf"),
    (EN, DOCS / "source" / "en", "lesson_03_solution.html", "03_homework_solution.pdf"),
    (EN, DOCS / "source" / "en", "lesson_04_notes.html", "04_pwm_cad_notes.pdf"),
    (EN, DOCS / "source" / "en", "lesson_05_plan.html", "05_lesson_plan_motors_cad.pdf"),
    (EN, DOCS / "source" / "en", "lesson_06_notes.html", "06_navigation_design_sonar.pdf"),
    (EN, DOCS / "source" / "en", "lesson_07_notes.html", "07_motors_encoders.pdf"),
    (EN, DOCS / "source" / "en", "lesson_08_notes.html", "08_sonar_and_stepper.pdf"),
    (EN, DOCS / "source" / "en", "lesson_09_notes.src.html", "09_sonar_driver_github.pdf"),
    (EN, DOCS / "source" / "en", "lesson_10_notes.src.html", "10_vectors_mecanum_encoders.pdf"),
    (PRIVATE, PRIVATE / "source", "plan_9_10.html", "09_10_plan_hodin_povodny.pdf"),
    (PRIVATE, PRIVATE / "source", "plan_9_novy.html", "09_hodina_plan.pdf"),
    (PRIVATE, PRIVATE / "source", "navod_auto.src.html", "09_13_auto_mecanum_navod.pdf"),
    (PRIVATE, PRIVATE / "source", "plan_10_11.html", "10_11_plan_hodin.pdf"),
    (PRIVATE, PRIVATE / "source", "plan_11_12.html", "11_12_plan_hodin.pdf"),
    (PRIVATE, PRIVATE / "source", "mecanum_vysvetlenie.src.html", "mecanum_a_motor_vysvetlenie.pdf"),
]

sys.path.insert(0, str(CODE_DIRS[0]))
from mecanum import mix  # noqa: E402

COMMENT = re.compile(r"(#.*)$")


def find_code(name: str) -> Path:
    if "/" in name:                      # cesta od koreňa repozitára, napr. esp32/sonar_radar/main.py
        return ROOT / name
    for folder in CODE_DIRS:
        if (folder / name).exists():
            return folder / name
    raise FileNotFoundError(name)


def code_block(name: str) -> str:
    path = find_code(name)
    lines = []
    for line in path.read_text("utf-8").rstrip().splitlines():
        esc = html.escape(line)
        if name.endswith(".py") and "#" in line and '"#' not in line:
            esc = COMMENT.sub(r'<span class="cmt">\1</span>', esc)
        lines.append(esc)
    shown = path.relative_to(ROOT).as_posix()
    return f'<div class="file">{shown}</div><pre class="listing">' + "\n".join(lines) + "</pre>"


def wheel_arrow(cx: float, cy: float, v: float) -> str:
    out = f'<rect x="{cx-9}" y="{cy-16}" width="18" height="32" rx="3" fill="#ddd" stroke="#333"/>'
    if abs(v) < 0.01:
        return out + f'<circle cx="{cx}" cy="{cy}" r="3.5" fill="#333"/>'
    tip = cy - 26 * abs(v) if v > 0 else cy + 26 * abs(v)
    color = "#2e7d32" if v > 0 else "#c62828"
    head = 6 if v > 0 else -6
    return out + (f'<line x1="{cx}" y1="{cy}" x2="{cx}" y2="{tip}" stroke="{color}" stroke-width="3.5"/>'
                  f'<path d="M{cx-6},{tip+head} L{cx},{tip} L{cx+6},{tip+head}" fill="none" '
                  f'stroke="{color}" stroke-width="3.5"/>')


def moves_figure() -> str:
    moves = [("dopredu", (1, 0, 0), "↑"), ("dozadu", (-1, 0, 0), "↓"),
             ("doľava bokom", (0, 1, 0), "←"), ("doprava bokom", (0, -1, 0), "→"),
             ("šikmo vpred vľavo", (1, 1, 0), "↖"), ("otočka doľava", (0, 0, 1), "⟲")]
    cells = []
    for i, (title, args, sym) in enumerate(moves):
        ox, oy = (i % 3) * 210, (i // 3) * 175
        fl, fr, rl, rr = mix(*args)
        cells.append(
            f'<text x="{ox+105}" y="{oy+22}" text-anchor="middle" font-weight="bold">{title}</text>'
            f'<rect x="{ox+65}" y="{oy+40}" width="80" height="100" rx="6" fill="none" stroke="#333"/>'
            f'<text x="{ox+105}" y="{oy+98}" text-anchor="middle" font-size="30">{sym}</text>'
            + wheel_arrow(ox + 50, oy + 62, fl) + wheel_arrow(ox + 160, oy + 62, fr)
            + wheel_arrow(ox + 50, oy + 118, rl) + wheel_arrow(ox + 160, oy + 118, rr)
            + f'<text class="m" x="{ox+105}" y="{oy+165}" text-anchor="middle">'
              f'FL {fl:+.0f}  FR {fr:+.0f}  RL {rl:+.0f}  RR {rr:+.0f}</text>')
    return ('<div class="fig"><svg viewBox="0 0 630 350" width="600">' + "".join(cells) + "</svg>"
            '<div class="cap">Čo robí každé koleso. Zelená šípka = točí sa dopredu, červená = dozadu, '
            'bodka = stojí. Čísla vyrátal priamo náš kód mix().</div></div>')


def render(src: Path) -> Path:
    """Vráti HTML pripravené na tlač (pre návod doplní kód a obrázok)."""
    if not src.name.endswith(".src.html"):
        return src
    text = src.read_text("utf-8")
    text = re.sub(r"<!--CODE:([\w./]+)-->", lambda m: code_block(m.group(1)), text)
    text = text.replace("<!--MOVES-->", moves_figure())
    out = src.with_name(src.name.replace(".src.html", ".html"))
    out.write_text(text, "utf-8")
    return out


def print_pdf(page: Path, pdf: Path) -> None:
    profile = Path(tempfile.mkdtemp(prefix="edge_pdf_"))   # vlastný profil pre každé PDF, inak sa Edge zasekne
    try:
        subprocess.run([str(EDGE), "--headless", "--disable-gpu", f"--user-data-dir={profile}",
                        "--no-pdf-header-footer", f"--print-to-pdf={pdf}", page.as_uri()],
                       check=True, timeout=120, capture_output=True)
    finally:
        shutil.rmtree(profile, ignore_errors=True)


if __name__ == "__main__":
    # python docs/build_docs.py            = všetko
    # python docs/build_docs.py 04 en      = len PDF, ktorých meno obsahuje "04" a cesta "en"
    wanted = sys.argv[1:]
    for out_dir, src_dir, src_name, pdf_name in PDFS:
        target = out_dir / pdf_name
        # "sk"/"en" = priečinok, ostatné = časť mena PDF ("en" by inak sedelo aj na "enkodery")
        if wanted and not all(out_dir.name == w if w in ("sk", "en") else w in pdf_name for w in wanted):
            continue
        src = src_dir / src_name
        if not src.exists():
            print("preskakujem (nie je tu):", src.relative_to(ROOT))
            continue
        out_dir.mkdir(exist_ok=True)
        page = render(src)
        print_pdf(page, target)
        if page != src:
            page.unlink()                # dočasné HTML s doplneným kódom netreba
        print("hotovo:", target.relative_to(ROOT))
