"""Generate TOEIC sample DOCX files with tags. Usage: python make_docx.py <out_dir> <tag_prefix>"""
import sys
from pathlib import Path

from docx import Document
from docx.shared import Pt, RGBColor

OUT = Path(sys.argv[1])
P = sys.argv[2] if len(sys.argv) > 2 else "MSSV"


def tag(doc, name, value=""):
    para = doc.add_paragraph()
    r = para.add_run(f"[{P}_{name}]")
    r.bold = True
    r.font.color.rgb = RGBColor(0xC0, 0x00, 0x00)
    if value != "":
        para.add_run(f" {value}")
    return para


def question(doc, number, stem, options, answer, hint, shuffle_a="YES"):
    tag(doc, "Q", f"{number}. {stem}" if stem else f"{number}.")
    for label, text in zip("ABCD", options):
        if text is not None:
            tag(doc, label, text)
    if answer:
        tag(doc, "ANSWER", answer)
    tag(doc, "HINT", hint)
    tag(doc, "SHUFFLE_A", shuffle_a)
    doc.add_paragraph()


PART5 = [
    (101, "Ms. Durkin asked for volunteers to help ------- with the employee fitness program.",
     ["she", "her", "hers", "herself"], "B",
     "Sau động từ 'help' cần đại từ tân ngữ → 'her'."),
    (102, "The new software allows employees to submit expense reports more ------- than before.",
     ["quick", "quickly", "quicker", "quickness"], "B",
     "Bổ nghĩa cho động từ 'submit' cần trạng từ → 'quickly'."),
    (103, "All visitors must sign in at the front desk ------- entering the laboratory.",
     ["before", "during", "until", "since"], "A",
     "Ngữ cảnh: ký tên TRƯỚC KHI vào phòng thí nghiệm → 'before'."),
    (104, "The quarterly report ------- to the board of directors next Monday.",
     ["presents", "presented", "will be presented", "is presenting"], "C",
     "'next Monday' là tương lai, chủ ngữ 'report' bị động → 'will be presented'."),
]

PART6_TEXT = (
    "With Global Strength Gym's 30-day trial period, you get the opportunity to try out our classes, "
    "equipment, and facilities. {{131}} It's completely risk-free! To sign up, we require your contact "
    "information and payment details, but you will only be charged if you are a member for {{132}} 30 days. "
    "If you decide within this time that you no longer want to be a member of Global Strength, {{133}} visit "
    "our Web site at www.gsgym.com. On the Membership page, elect to {{134}} your membership and enter the "
    "necessary information. It's that easy!"
)
PART6 = [
    (131, ["Throughout the trial, you pay nothing and sign no contract.",
           "Weight-lifting classes are not currently available.",
           "A cash deposit is required when you sign up for membership.",
           "All questions should be e-mailed to customerservice@gsgym.com."], "A",
     "Câu sau nói 'completely risk-free' → không trả tiền, không ký hợp đồng."),
    (132, ["not even", "almost", "over", "less than"], "C",
     "Chỉ bị tính phí nếu là thành viên HƠN 30 ngày → 'over'."),
    (133, ["justly", "regularly", "evenly", "simply"], "D",
     "'simply visit our Web site' = chỉ cần truy cập website."),
    (134, ["extend", "renew", "cancel", "initiate"], "C",
     "Ngữ cảnh: không muốn làm thành viên nữa → 'cancel' (hủy)."),
]

PART7_EMAIL = (
    "To: All staff\nFrom: Linda Park, Facilities Manager\nDate: March 3\nSubject: Parking lot repairs\n\n"
    "Starting Monday, March 10, the north parking lot will be closed for resurfacing. The work is expected "
    "to take five days. During this time, employees may park in the south lot or at the Riverside Garage, "
    "where the company will cover the daily fee. Please show your employee badge at the garage entrance. "
    "We apologize for any inconvenience."
)
PART7 = [
    (147, "What is the purpose of the e-mail?",
     ["To announce a temporary closure", "To introduce a new manager",
      "To request volunteers", "To change working hours"], "A",
     "Email thông báo bãi đỗ xe phía bắc đóng cửa tạm thời để sửa chữa."),
    (148, "What are employees asked to do at the Riverside Garage?",
     ["Pay the daily fee", "Show an employee badge", "Arrive before 8 A.M.", "Register online"], "B",
     "'Please show your employee badge at the garage entrance.'"),
]


def build(path: Path, broken: bool = False) -> None:
    doc = Document()
    doc.styles["Normal"].font.name = "Arial"
    doc.styles["Normal"].font.size = Pt(11)
    doc.add_heading("TOEIC READING – ĐỀ MẪU CÓ GẮN TAGS", level=1)
    tag(doc, "EXAM_START")
    tag(doc, "TITLE", "TOEIC Reading – Đề mẫu số 1")
    tag(doc, "DURATION", "75")
    tag(doc, "SHUFFLE_Q", "YES")
    doc.add_paragraph()

    tag(doc, "PART", "5")
    tag(doc, "DIRECTIONS", "A word or phrase is missing in each of the sentences below. Select the best answer.")
    for i, (n, stem, opts, ans, hint) in enumerate(PART5):
        if broken and n == 103:
            ans = ""  # deliberate error: missing answer
        tag(doc, "GROUP_START", "STANDALONE")
        question(doc, n, stem, opts, ans, hint)
        tag(doc, "GROUP_END")
    tag(doc, "PART_END")
    doc.add_paragraph()

    tag(doc, "PART", "6")
    tag(doc, "DIRECTIONS", "Read the texts that follow. A word, phrase, or sentence is missing in parts of each text.")
    tag(doc, "GROUP_START", "TEXT_COMPLETION")
    tag(doc, "SHUFFLE_Q", "NO")
    tag(doc, "INSTRUCTION", "Questions 131-134 refer to the following advertisement.")
    tag(doc, "PASSAGE", "Advertisement")
    doc.add_paragraph(PART6_TEXT)
    tag(doc, "PASSAGE_END")
    for n, opts, ans, hint in PART6:
        question(doc, n, "", opts, ans, hint, shuffle_a="NO" if n == 131 else "YES")
    tag(doc, "GROUP_END")
    tag(doc, "PART_END")
    doc.add_paragraph()

    tag(doc, "PART", "7")
    tag(doc, "DIRECTIONS", "Read the texts and select the best answer for each question.")
    tag(doc, "GROUP_START", "SINGLE_PASSAGE")
    tag(doc, "INSTRUCTION", "Questions 147-148 refer to the following e-mail.")
    tag(doc, "PASSAGE", "E-mail")
    for line in PART7_EMAIL.split("\n"):
        doc.add_paragraph(line)
    tag(doc, "PASSAGE_END")
    for n, stem, opts, ans, hint in PART7:
        if broken and n == 148:
            n = 150  # deliberate error: wrong question order
        question(doc, n, stem, opts, ans, hint)
    tag(doc, "GROUP_END")
    tag(doc, "PART_END")
    tag(doc, "EXAM_END")
    doc.save(path)


OUT.mkdir(parents=True, exist_ok=True)
build(OUT / "TOEIC_Reading_DeMau_Tags.docx")
build(OUT / "TOEIC_Reading_DeMau_LOI_thieu-dap-an_sai-thu-tu.docx", broken=True)
print("ok")
