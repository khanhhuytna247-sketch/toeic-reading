"""DEMO practice test 4 (original content written for this project)."""

from app.toeic.demo.model import DemoExam, Group, Passage, blank, q

PART5 = (
    q(
        "New employees must complete the ------- program during their first week.",
        "orientation",
        "orient",
        "oriented",
        "orientate",
        "A",
        "Sau 'the' và trước danh từ 'program' cần danh từ ghép → 'orientation program' (chương trình định hướng).",
    ),
    q(
        "The apartment is located ------- walking distance of several shops and restaurants.",
        "within",
        "inside",
        "between",
        "beyond",
        "A",
        "Cụm cố định 'within walking distance of' = trong khoảng đi bộ tới.",
    ),
    q(
        "Ms. Grant was ------- recognized for her contributions to the community garden project.",
        "public",
        "publicly",
        "publicity",
        "publicize",
        "B",
        "Bổ nghĩa cho 'recognized' cần trạng từ → 'publicly'.",
    ),
    q(
        "The human resources department is reviewing ------- applications for the engineering position.",
        "numerous",
        "numerously",
        "number",
        "numbering",
        "A",
        "Trước danh từ 'applications' cần tính từ → 'numerous' (nhiều).",
    ),
    q(
        "The landlord agreed to repair the heating system ------- the end of the week.",
        "by",
        "until",
        "on",
        "at",
        "A",
        "'by the end of the week' = trước/chậm nhất cuối tuần.",
    ),
    q(
        "Employees ------- wish to work from home must get approval from their supervisor.",
        "who",
        "which",
        "whose",
        "whom",
        "A",
        "Đại từ quan hệ làm chủ ngữ, chỉ người → 'who'.",
    ),
    q(
        "The city council voted to ------- the opening hours of public parks in summer.",
        "extend",
        "extension",
        "extensive",
        "extensively",
        "A",
        "'vote to + V nguyên mẫu' → 'extend' (kéo dài).",
    ),
    q(
        "Mr. Haddad has ------- experience in property management than any other candidate.",
        "more",
        "most",
        "much",
        "many",
        "A",
        "So sánh hơn với 'than' → 'more experience'.",
    ),
    q(
        "Residents are asked to place recycling bins on the curb ------- 7 A.M. on Tuesdays.",
        "before",
        "since",
        "while",
        "during",
        "A",
        "Đặt thùng TRƯỚC 7 giờ sáng → 'before'.",
    ),
    q(
        "The volunteers worked ------- to prepare the community center for the festival.",
        "tireless",
        "tirelessly",
        "tiredness",
        "tiring",
        "B",
        "Bổ nghĩa cho động từ 'worked' cần trạng từ → 'tirelessly' (không mệt mỏi).",
    ),
    q(
        "The company's benefits package ------- health insurance and a retirement plan.",
        "include",
        "includes",
        "including",
        "inclusion",
        "B",
        "Chủ ngữ số ít 'package' → động từ 'includes'.",
    ),
    q(
        "Please submit your timesheet to ------- manager every Friday afternoon.",
        "you",
        "your",
        "yours",
        "yourself",
        "B",
        "Trước danh từ 'manager' cần tính từ sở hữu → 'your'.",
    ),
    q(
        "The office building was renovated to make it more ------- for people with disabilities.",
        "access",
        "accessible",
        "accessibly",
        "accessibility",
        "B",
        "'make something more + tính từ' → 'accessible'.",
    ),
    q(
        "------- the high demand, the job fair will be held in a larger hall this year.",
        "Because of",
        "Even though",
        "As long as",
        "So that",
        "A",
        "Sau chỗ trống là cụm danh từ → 'Because of'.",
    ),
    q(
        "The new manager is known for ------- clear goals and supporting her team.",
        "set",
        "sets",
        "setting",
        "to set",
        "C",
        "Sau giới từ 'for' cần V-ing → 'setting'.",
    ),
    q(
        "Tenants must give at least sixty days' notice ------- moving out of the apartment.",
        "before",
        "after",
        "since",
        "until",
        "A",
        "Báo trước 60 ngày TRƯỚC KHI chuyển đi → 'before'.",
    ),
    q(
        "The library's new reading room is ------- larger than the old one.",
        "much",
        "very",
        "too",
        "so",
        "A",
        "Nhấn mạnh so sánh hơn dùng 'much' + larger.",
    ),
    q(
        "All job applicants will be ------- of the interview results by e-mail.",
        "informed",
        "informing",
        "inform",
        "information",
        "A",
        "Bị động 'will be informed' = sẽ được thông báo.",
    ),
    q(
        "Ms. Okoye ------- as the head of the planning committee since last spring.",
        "has served",
        "serves",
        "served",
        "will serve",
        "A",
        "'since last spring' → hiện tại hoàn thành 'has served'.",
    ),
    q(
        "The real estate agent showed us three houses, but ------- of them had a garden.",
        "none",
        "neither",
        "nothing",
        "no",
        "A",
        "Ba ngôi nhà (hơn hai) → 'none of them'.",
    ),
    q(
        "The workshop will help participants communicate more ------- with their colleagues.",
        "effective",
        "effectively",
        "effect",
        "effectiveness",
        "B",
        "Bổ nghĩa cho 'communicate' cần trạng từ → 'effectively'.",
    ),
    q(
        "The rent includes water and electricity, ------- the internet is charged separately.",
        "but",
        "so",
        "and",
        "or",
        "A",
        "Ý đối lập: bao gồm điện nước NHƯNG internet tính riêng → 'but'.",
    ),
    q(
        "The annual employee survey is ------- and takes about ten minutes to complete.",
        "anonymous",
        "anonymously",
        "anonymity",
        "anonymousness",
        "A",
        "Sau 'is' cần tính từ → 'anonymous' (ẩn danh).",
    ),
    q(
        "Mr. Silva will be ------- for organizing the company's charity run this year.",
        "in charge",
        "on duty",
        "at work",
        "in place",
        "A",
        "'be in charge of/for' = phụ trách.",
    ),
    q(
        "The property is ------- priced compared with similar homes in the area.",
        "reasonable",
        "reasonably",
        "reason",
        "reasoning",
        "B",
        "Bổ nghĩa cho 'priced' cần trạng từ → 'reasonably'.",
    ),
    q(
        "Staff members are encouraged to share ------- ideas at the monthly meeting.",
        "they",
        "their",
        "them",
        "theirs",
        "B",
        "Trước danh từ 'ideas' cần tính từ sở hữu → 'their'.",
    ),
    q(
        "The community center offers free English classes ------- Monday and Wednesday evenings.",
        "on",
        "in",
        "at",
        "by",
        "A",
        "Trước ngày trong tuần dùng 'on'.",
    ),
    q(
        "The company will hire twenty seasonal workers to ------- with the holiday rush.",
        "cope",
        "cover",
        "carry",
        "catch",
        "A",
        "'cope with' = đối phó với.",
    ),
    q(
        "The parking garage is reserved ------- for residents of the building.",
        "exclusive",
        "exclusively",
        "exclusion",
        "exclude",
        "B",
        "Bổ nghĩa cho 'reserved' cần trạng từ → 'exclusively' (chỉ dành riêng).",
    ),
    q(
        "If the weather ------- good, the company picnic will be held in Lakeside Park.",
        "is",
        "was",
        "will be",
        "being",
        "A",
        "Câu điều kiện loại 1: If + hiện tại đơn → 'is'.",
    ),
)

PART6 = (
    Group(
        "TEXT_COMPLETION",
        "e-mail",
        (
            Passage(
                "E-mail",
                "To: All Employees\nFrom: Hannah Webb, Human Resources\nSubject: Flexible working hours\n"
                "Starting next month, employees may choose to begin work at any time between 7 A.M. and 10 A.M. "
                "Everyone will still be {{1}} to work eight hours a day. "
                "{{2}}. Please discuss your preferred schedule with your manager {{3}} May 15. "
                "We believe this change will help staff {{4}} work and family responsibilities.",
            ),
        ),
        (
            blank(
                "expected",
                "expecting",
                "expectation",
                "expects",
                "A",
                "'be expected to do sth' = được yêu cầu/kỳ vọng làm gì.",
            ),
            blank(
                "All staff must be present for team meetings between 10 A.M. and noon",
                "The cafeteria will close at 2 P.M.",
                "Last year's survey was sent by mail",
                "Several managers retired this year",
                "A",
                "Bổ sung quy định giờ bắt buộc có mặt dù giờ làm linh hoạt.",
            ),
            blank(
                "by", "until", "since", "from", "A", "'by May 15' = trước ngày 15/5."
            ),
            blank(
                "balance",
                "balancing",
                "balanced",
                "balances",
                "A",
                "'help someone + V nguyên mẫu' → 'balance'.",
            ),
        ),
    ),
    Group(
        "TEXT_COMPLETION",
        "advertisement",
        (
            Passage(
                "Advertisement",
                "For Rent: Bright Two-Bedroom Apartment\n"
                "This {{1}} renovated apartment on Willow Street features a modern kitchen, two bathrooms and a large balcony. "
                "It is just a five-minute walk {{2}} the Riverside subway station. "
                "{{3}}. Rent is $1,650 per month, including water and heating. "
                "To arrange a viewing, please {{4}} Coastal Properties at 555-0126.",
            ),
        ),
        (
            blank(
                "recently",
                "recent",
                "recentness",
                "more recent",
                "A",
                "Bổ nghĩa cho tính từ 'renovated' cần trạng từ → 'recently'.",
            ),
            blank(
                "from",
                "of",
                "on",
                "at",
                "A",
                "'a five-minute walk from' = cách ... 5 phút đi bộ.",
            ),
            blank(
                "Pets are welcome with an additional deposit",
                "The subway station is being rebuilt",
                "The owner lives in another country",
                "Most apartments in the area are smaller",
                "A",
                "Thông tin bổ sung về điều kiện thuê.",
            ),
            blank(
                "contact",
                "contacting",
                "contacted",
                "contacts",
                "A",
                "'please + V nguyên mẫu' → 'contact'.",
            ),
        ),
    ),
    Group(
        "TEXT_COMPLETION",
        "notice",
        (
            Passage(
                "Notice",
                "Community Clean-Up Day\n"
                "The Maple Grove Residents' Association invites everyone to join our spring clean-up on Saturday, April 12. "
                "Volunteers will {{1}} at the north entrance of Maple Grove Park at 9 A.M. "
                "Gloves, bags and tools will be provided, so you do not need to bring {{2}}. "
                "{{3}}. Last year, more than 80 residents took part, and we collected over 200 bags of litter. "
                "Let's make this year even more {{4}}!",
            ),
        ),
        (
            blank(
                "gather",
                "gathering",
                "gathered",
                "gathers",
                "A",
                "Sau 'will' cần động từ nguyên mẫu → 'gather' (tập trung).",
            ),
            blank(
                "anything",
                "something",
                "nothing",
                "everything",
                "A",
                "Câu phủ định 'do not need to bring anything'.",
            ),
            blank(
                "Lunch will be served to all volunteers at noon",
                "The park will be closed for the rest of the year",
                "Membership fees will increase in May",
                "The association was founded by local business owners",
                "A",
                "Thông tin cho tình nguyện viên trong ngày dọn dẹp.",
            ),
            blank(
                "successful",
                "success",
                "successfully",
                "succeed",
                "A",
                "'make something more + tính từ' → 'successful'.",
            ),
        ),
    ),
    Group(
        "TEXT_COMPLETION",
        "article",
        (
            Passage(
                "Article",
                "Mentoring Program Helps New Hires\n"
                "Six months ago, Torrance Engineering launched a mentoring program that pairs each new employee with an experienced colleague. "
                "The results have been {{1}}. Employees in the program report feeling more confident and better informed about company procedures. "
                "{{2}}. According to HR director Paul Nguyen, only 4 percent of new hires left the company within their first six months, {{3}} 12 percent the year before. "
                "The company now plans to offer the program to interns {{4}}.",
            ),
        ),
        (
            blank(
                "impressive",
                "impressively",
                "impress",
                "impression",
                "A",
                "Sau 'have been' cần tính từ → 'impressive'.",
            ),
            blank(
                "Fewer of them are leaving the company early",
                "The program will be canceled next year",
                "Most mentors would like a higher salary",
                "The company was founded thirty years ago",
                "A",
                "Câu sau đưa số liệu tỷ lệ nghỉ việc giảm → ít người rời công ty sớm hơn.",
            ),
            blank(
                "compared with",
                "according to",
                "instead of",
                "in addition to",
                "A",
                "So sánh 4% với 12% năm trước → 'compared with'.",
            ),
            blank(
                "as well",
                "either",
                "too much",
                "so far",
                "A",
                "'as well' = cũng (mở rộng cho thực tập sinh).",
            ),
        ),
    ),
)

PART7 = (
    Group(
        "SINGLE_PASSAGE",
        "notice",
        (
            Passage(
                "Notice",
                "Attention Residents of Birchwood Apartments\n"
                "The water supply to Buildings A and B will be turned off on Wednesday, July 9, from 10 A.M. to 2 P.M. while pipes are replaced. "
                "Building C will not be affected. We recommend storing some water in advance. "
                "Questions may be directed to the management office in Building C.",
            ),
        ),
        (
            q(
                "Why will the water be turned off?",
                "For pipe replacement",
                "To save money",
                "Because of a storm",
                "For a water test",
                "A",
                "'while pipes are replaced'.",
            ),
            q(
                "Where is the management office?",
                "In Building A",
                "In Building B",
                "In Building C",
                "Next to the parking lot",
                "C",
                "'the management office in Building C'.",
            ),
        ),
    ),
    Group(
        "SINGLE_PASSAGE",
        "text message",
        (
            Passage(
                "Text message",
                "From: Aaron Price (4:05 P.M.)\n"
                "Hi Melissa, I'm at the Larch Street property with the buyers now. They love the house but want to see the basement, "
                "and I don't have that key. Is it in the office? If so, could you bring it over? We'll be here until 5.",
            ),
        ),
        (
            q(
                "Who most likely is Mr. Price?",
                "A real estate agent",
                "A building inspector",
                "A locksmith",
                "A homeowner",
                "A",
                "Dẫn người mua xem nhà → môi giới bất động sản.",
            ),
            q(
                "What does Mr. Price ask Melissa to do?",
                "Call the buyers",
                "Bring a key",
                "Lock the office",
                "Inspect the basement",
                "B",
                "'could you bring it over?' (chìa khóa tầng hầm).",
            ),
        ),
    ),
    Group(
        "SINGLE_PASSAGE",
        "directory",
        (Passage("Building directory", image="exam4_building_directory.png"),),
        (
            q(
                "On which floor is the dental clinic?",
                "1",
                "2",
                "3",
                "4",
                "B",
                "Orchid Dental Clinic ở tầng 2.",
            ),
            q(
                "Which company occupies two floors?",
                "Cafe Novo",
                "Pemberton & Hale",
                "Vantage Marketing Group",
                "Orchid Dental Clinic",
                "C",
                "Vantage Marketing Group ở tầng 4 và 5.",
            ),
            q(
                "What must a visitor to the management office do?",
                "Use Elevator B",
                "Call the office first",
                "Use the stairs",
                "Show a parking permit",
                "A",
                "Văn phòng quản lý ở tầng 6; tầng 5–6 chỉ đi bằng thang máy B.",
            ),
        ),
    ),
    Group(
        "SINGLE_PASSAGE",
        "e-mail",
        (
            Passage(
                "E-mail",
                "To: Jamal Carter\nFrom: Leah Morgan, Talent Acquisition, Orbis Software\nDate: February 4\nSubject: Interview invitation\n"
                "Dear Mr. Carter,\nThank you for applying for the position of junior data analyst. "
                "We would like to invite you to a video interview on Tuesday, February 11, at 3 P.M. "
                "The interview will last about 45 minutes and will include a short practical exercise using spreadsheet software. "
                "Please reply by February 7 to confirm that this time works for you.\nBest regards,\nLeah Morgan",
            ),
        ),
        (
            q(
                "What is the purpose of the e-mail?",
                "To offer a job",
                "To arrange an interview",
                "To reject an application",
                "To request references",
                "B",
                "Mời phỏng vấn video.",
            ),
            q(
                "What will Mr. Carter be asked to do during the interview?",
                "Give a presentation",
                "Complete a practical task",
                "Meet the team in person",
                "Bring his diploma",
                "B",
                "'a short practical exercise using spreadsheet software'.",
            ),
            q(
                "By when should Mr. Carter respond?",
                "February 4",
                "February 7",
                "February 11",
                "February 14",
                "B",
                "'Please reply by February 7'.",
            ),
        ),
    ),
    Group(
        "SINGLE_PASSAGE",
        "job advertisement",
        (
            Passage(
                "Job advertisement",
                "Office Coordinator - Hollins Architecture\n"
                "Hollins Architecture is seeking an organized and friendly office coordinator for our downtown studio. "
                "Duties include answering phones, ordering supplies, scheduling meetings and welcoming clients. "
                "Applicants should have at least two years of office experience and be comfortable using scheduling software. "
                "This is a full-time position with flexible hours on Fridays. "
                "Send your résumé and a short cover letter to jobs@hollinsarch.com by May 30.",
            ),
        ),
        (
            q(
                "What is NOT listed as a duty of the job?",
                "Ordering supplies",
                "Greeting clients",
                "Designing buildings",
                "Arranging meetings",
                "C",
                "Thiết kế tòa nhà không có trong mô tả.",
            ),
            q(
                "What is a requirement for the position?",
                "A degree in architecture",
                "Office experience",
                "A driver's license",
                "Fluency in two languages",
                "B",
                "'at least two years of office experience'.",
            ),
        ),
    ),
    Group(
        "SINGLE_PASSAGE",
        "online chat discussion",
        (
            Passage(
                "Online chat",
                "Diana Ruiz [1:30 P.M.]: The new desks for the third floor arrive tomorrow. Where should we put the old ones?\n"
                "Peter Hall [1:32 P.M.]: The storage room is full. Maybe we could donate them?\n"
                "Diana Ruiz [1:33 P.M.]: Good idea. The community center on Oak Street was looking for furniture.\n"
                "Kim Sato [1:35 P.M.]: I volunteer there. I'll ask if they can pick them up on Friday.\n"
                "Peter Hall [1:36 P.M.]: Perfect. That gives us one day to clear the floor.",
            ),
        ),
        (
            q(
                "What are the writers discussing?",
                "Buying new desks",
                "What to do with old furniture",
                "Renting a storage room",
                "Moving to a new office",
                "B",
                "Xử lý bàn cũ.",
            ),
            q(
                "What is suggested about Ms. Sato?",
                "She works at a furniture store.",
                "She has a connection to the community center.",
                "She manages the storage room.",
                "She will deliver the new desks.",
                "B",
                "'I volunteer there'.",
            ),
            q(
                'At 1:36 P.M., what does Mr. Hall mean when he writes, "That gives us one day to clear the floor"?',
                "They must clean the floor.",
                "They will have time to move the old desks out.",
                "The new desks will be late.",
                "The office will close for a day.",
                "B",
                "Có một ngày để dọn bàn cũ ra khỏi tầng.",
            ),
        ),
    ),
    Group(
        "SINGLE_PASSAGE",
        "article",
        (
            Passage(
                "Article",
                "Co-Working Spaces Grow in Suburbs\n"
                "As more companies allow employees to work from home part of the week, co-working spaces are opening outside city centers. "
                "In the town of Ridgefield, two new co-working spaces have opened this year alone. "
                "Members pay a monthly fee to use desks, meeting rooms and high-speed internet. "
                '"Many of our members live nearby and don\'t want to commute downtown every day," said Carla Dunn, owner of WorkNest Ridgefield. '
                "WorkNest plans to add a children's play area next year so that parents can work while their children are cared for.",
            ),
        ),
        (
            q(
                "What is the article mainly about?",
                "Rising rents downtown",
                "The growth of shared workplaces in suburbs",
                "A new train line",
                "Problems with home internet",
                "B",
                "Không gian làm việc chung mở ở ngoại ô.",
            ),
            q(
                "What do members of co-working spaces pay for?",
                "Free meals",
                "The use of shared facilities",
                "Transportation downtown",
                "Training courses",
                "B",
                "'to use desks, meeting rooms and high-speed internet'.",
            ),
            q(
                "Why do many members use WorkNest Ridgefield?",
                "It is cheaper than home.",
                "They want to avoid long commutes.",
                "Their companies require it.",
                "It is open all night.",
                "B",
                "'don't want to commute downtown every day'.",
            ),
            q(
                "What does WorkNest plan to add?",
                "A cafe",
                "A gym",
                "A play area for children",
                "More parking",
                "C",
                "'a children's play area'.",
            ),
        ),
    ),
    Group(
        "SINGLE_PASSAGE",
        "form",
        (
            Passage(
                "Form",
                "Maintenance Request Form - Parkside Lofts\nResident: Olivia Chen   Unit: 4D\nDate submitted: November 3\n"
                "Problem: The kitchen sink drains very slowly, and there is a leak under the bathroom sink.\n"
                "Preferred time: Weekday mornings before 11 A.M.\nPermission to enter when resident is absent: Yes\n"
                "Office use only - Assigned to: M. Torres   Completed: November 5",
            ),
        ),
        (
            q(
                "What is the problem reported?",
                "A broken window",
                "Plumbing issues",
                "A faulty heater",
                "A noisy neighbor",
                "B",
                "Bồn rửa thoát nước chậm và rò rỉ → vấn đề đường ống.",
            ),
            q(
                "What is indicated about Ms. Chen?",
                "She will be away until November 5.",
                "She allows staff to enter her unit when she is out.",
                "She lives on the first floor.",
                "She prefers afternoon visits.",
                "B",
                "'Permission to enter when resident is absent: Yes'.",
            ),
            q(
                "When was the work completed?",
                "November 3",
                "November 4",
                "November 5",
                "November 11",
                "C",
                "'Completed: November 5'.",
            ),
        ),
    ),
    Group(
        "SINGLE_PASSAGE",
        "letter",
        (
            Passage(
                "Letter",
                "Dear Mr. Fontaine,\n"
                "On behalf of the Westfield Food Bank, I would like to thank Fontaine Logistics for donating the use of two delivery trucks during our holiday food drive. "
                "Thanks to your support, our volunteers delivered more than 1,200 food boxes to families across the region, nearly twice as many as last year. "
                "We would be honored if you would join us at our volunteer appreciation dinner on January 18.\n"
                "With gratitude,\nRuth Akinyi, Director",
            ),
        ),
        (
            q(
                "Why did Ms. Akinyi write the letter?",
                "To ask for a donation",
                "To thank a company for its help",
                "To hire a delivery company",
                "To announce a food sale",
                "B",
                "Cảm ơn Fontaine Logistics.",
            ),
            q(
                "What did Fontaine Logistics provide?",
                "Food boxes",
                "Volunteers",
                "Delivery vehicles",
                "A warehouse",
                "C",
                "'donating the use of two delivery trucks'.",
            ),
            q(
                "What is suggested about last year's food drive?",
                "It delivered about 600 boxes.",
                "It was canceled.",
                "It used more trucks.",
                "It was held in summer.",
                "A",
                "Năm nay 1.200 hộp, 'nearly twice as many as last year' → khoảng 600.",
            ),
        ),
    ),
    Group(
        "SINGLE_PASSAGE",
        "e-mail",
        (
            Passage(
                "E-mail",
                "To: All Staff\nFrom: Facilities Team\nSubject: Office move\n"
                "[1] As you know, our team will move to the 8th floor of the Corbin Building on the weekend of June 21. "
                "Please pack the items on your desk into the boxes provided by Thursday evening. [2] "
                "Label each box with your name and new desk number, which you will receive by e-mail on Wednesday. "
                "The movers will transport all boxes and computers. [3] "
                "Please take personal valuables home before the move. [4]",
            ),
        ),
        (
            q(
                "What is the e-mail mainly about?",
                "A building renovation",
                "Preparing for an office move",
                "New security rules",
                "A change in desk assignments",
                "B",
                "Chuẩn bị chuyển văn phòng.",
            ),
            q(
                "By when must employees pack their desks?",
                "Wednesday",
                "Thursday evening",
                "Friday",
                "June 21",
                "B",
                "'by Thursday evening'.",
            ),
            q(
                "What will employees receive on Wednesday?",
                "Boxes",
                "Their new desk numbers",
                "A new computer",
                "A parking permit",
                "B",
                "Số bàn mới gửi qua e-mail ngày thứ Tư.",
            ),
            q(
                "In which of the positions marked [1], [2], [3] and [4] does the following sentence best belong? "
                '"Additional boxes can be picked up from the reception desk."',
                "[1]",
                "[2]",
                "[3]",
                "[4]",
                "B",
                "Ngay sau câu đóng gói vào thùng được cấp → thêm thùng lấy ở lễ tân → [2].",
            ),
        ),
    ),
    Group(
        "DOUBLE_PASSAGE",
        "web page and e-mail",
        (
            Passage(
                "Web page",
                "Greenbank Community Center - Evening Courses (Fall Term)\n"
                "Introduction to Photography - Mondays, 7-9 P.M. - $120\n"
                "Conversational Spanish - Tuesdays, 6-8 P.M. - $95\n"
                "Personal Finance Basics - Wednesdays, 7-8:30 P.M. - $80\n"
                "Pottery for Beginners - Thursdays, 6-9 P.M. - $150 (materials included)\n"
                "All courses run for eight weeks starting September 8. Greenbank residents receive a 10 percent discount.",
            ),
            Passage(
                "E-mail",
                "To: courses@greenbankcc.org\nFrom: Tomas Novak\n"
                "Hello,\nI would like to register for the photography course. I just moved to Greenbank last month. "
                "Do I need to show proof of address to receive the resident discount? "
                "Also, will I need my own camera, or can I borrow one?\nThank you,\nTomas Novak",
            ),
        ),
        (
            q(
                "Which course includes materials in its price?",
                "Introduction to Photography",
                "Conversational Spanish",
                "Personal Finance Basics",
                "Pottery for Beginners",
                "D",
                "'(materials included)' cho lớp gốm.",
            ),
            q(
                "On what day will Mr. Novak's course meet?",
                "Monday",
                "Tuesday",
                "Wednesday",
                "Thursday",
                "A",
                "Lớp nhiếp ảnh vào thứ Hai.",
            ),
            q(
                "How much will Mr. Novak most likely pay?",
                "$108",
                "$120",
                "$130",
                "$135",
                "A",
                "$120 giảm 10% cho cư dân → $108.",
            ),
            q(
                "What is true about all the courses?",
                "They last eight weeks.",
                "They are held on weekends.",
                "They are free for residents.",
                "They require a camera.",
                "A",
                "'All courses run for eight weeks'.",
            ),
            q(
                "What does Mr. Novak ask about?",
                "Changing to another course",
                "Borrowing equipment",
                "Parking at the center",
                "Getting a refund",
                "B",
                "Hỏi có mượn được máy ảnh không.",
            ),
        ),
    ),
    Group(
        "DOUBLE_PASSAGE",
        "memo and e-mail",
        (
            Passage(
                "Memo",
                "To: All Staff\nFrom: Human Resources\nSubject: Employee wellness program\n"
                "Beginning March 1, the company will cover 50 percent of the cost of gym memberships, up to $30 per month. "
                "Employees may also attend free yoga classes in Conference Room B on Tuesdays and Thursdays at 12:15 P.M. "
                "To join the gym reimbursement program, submit a copy of your membership contract to HR.",
            ),
            Passage(
                "E-mail",
                "To: Human Resources\nFrom: Daniel Kim\n"
                "Hello,\nI joined FitZone last week, and my membership costs $70 per month. I have attached my contract. "
                "I would also like to attend the yoga classes, but I have a regular client call every Thursday at noon. "
                "Will the Tuesday class continue during the summer?\nDaniel Kim",
            ),
        ),
        (
            q(
                "What is the memo mainly about?",
                "A new health benefit",
                "Changes to working hours",
                "A new conference room",
                "A company sports team",
                "A",
                "Chương trình chăm sóc sức khỏe nhân viên.",
            ),
            q(
                "How much will the company pay toward Mr. Kim's membership each month?",
                "$30",
                "$35",
                "$50",
                "$70",
                "A",
                "50% của $70 = $35 nhưng tối đa $30 → $30.",
            ),
            q(
                "What did Mr. Kim send with his e-mail?",
                "A receipt for yoga classes",
                "His gym contract",
                "A medical form",
                "His work schedule",
                "B",
                "'I have attached my contract'.",
            ),
            q(
                "Why can Mr. Kim NOT attend the Thursday class?",
                "He works from home on Thursdays.",
                "He has a meeting with a client.",
                "The class is full.",
                "He is on vacation.",
                "B",
                "Có cuộc gọi với khách hàng mỗi thứ Năm.",
            ),
            q(
                "Where are the yoga classes held?",
                "At FitZone",
                "In Conference Room B",
                "In the cafeteria",
                "Outdoors",
                "B",
                "'in Conference Room B'.",
            ),
        ),
    ),
    Group(
        "TRIPLE_PASSAGE",
        "listing, e-mail and lease summary",
        (
            Passage(
                "Listing",
                "Office Space for Lease - 220 Harbor Street\n"
                "Suite 300: 1,200 sq. ft., 4 private offices, $3,000/month\n"
                "Suite 410: 800 sq. ft., open plan, $2,100/month\n"
                "Suite 505: 1,800 sq. ft., 6 private offices and kitchen, $4,400/month\n"
                "Leases of two years or longer include one month free. Parking spaces are available for $90 per month each.",
            ),
            Passage(
                "E-mail",
                "To: leasing@harborstreetoffices.com\nFrom: Irina Volkova, Volkova Translation Services\n"
                "Hello,\nOur company currently has seven employees and plans to hire three more next year. "
                "We need at least five private offices and a place where staff can prepare lunch. "
                "We would like to sign a two-year lease starting April 1 and will need two parking spaces.\nIrina Volkova",
            ),
            Passage(
                "Lease summary",
                "Lease Summary - 220 Harbor Street\nTenant: Volkova Translation Services\nSuite: 505\n"
                "Term: 24 months, beginning April 1\nMonthly rent: $4,400 (first month free)\nParking: 2 spaces - $180 per month",
            ),
        ),
        (
            q(
                "Which suite has no private offices?",
                "Suite 300",
                "Suite 410",
                "Suite 505",
                "None of them",
                "B",
                "Suite 410 là 'open plan'.",
            ),
            q(
                "Why did Ms. Volkova choose Suite 505?",
                "It is the cheapest.",
                "It has enough offices and a kitchen.",
                "It is on the top floor.",
                "It includes free parking.",
                "B",
                "Cần ≥ 5 phòng riêng và chỗ nấu ăn.",
            ),
            q(
                "How many employees will Volkova Translation Services probably have next year?",
                "Five",
                "Seven",
                "Ten",
                "Twelve",
                "C",
                "7 người + tuyển thêm 3 = 10.",
            ),
            q(
                "What will Volkova Translation Services receive?",
                "A discount on parking",
                "One month without rent",
                "Free furniture",
                "A larger suite",
                "B",
                "Thuê ≥ 2 năm được miễn 1 tháng.",
            ),
            q(
                "How much will the company pay each month for parking?",
                "$90",
                "$180",
                "$270",
                "$4,400",
                "B",
                "2 chỗ × $90 = $180.",
            ),
        ),
    ),
    Group(
        "TRIPLE_PASSAGE",
        "notice, e-mail and schedule",
        (
            Passage(
                "Notice",
                "Riverside Volunteer Network - Tree Planting Weekend\n"
                "Help us plant 500 trees along the Riverside Trail on May 17 and 18! "
                "Volunteers must be at least 16 years old; younger volunteers may join if accompanied by an adult. "
                "Register online by May 10. Each volunteer will be assigned to one three-hour shift.",
            ),
            Passage(
                "E-mail",
                "To: info@riversidevolunteers.org\nFrom: Grace Holloway\nDate: May 8\n"
                "Hello,\nI registered online for the tree planting event and would like to bring my 14-year-old son, who is very interested in nature. "
                "I will be with him the whole time. We are available only on Sunday morning. Is that acceptable?\nGrace Holloway",
            ),
            Passage(
                "Schedule",
                "Tree Planting Shifts\nSaturday, May 17: 8-11 A.M. (Section A) | 1-4 P.M. (Section B)\n"
                "Sunday, May 18: 9 A.M.-12 P.M. (Section C) | 1-4 P.M. (Section D)\n"
                "Volunteers should bring water and wear closed shoes. Gloves and tools are provided.",
            ),
        ),
        (
            q(
                "What is the purpose of the event?",
                "To clean a river",
                "To plant trees along a trail",
                "To build a new trail",
                "To raise money",
                "B",
                "Trồng 500 cây dọc Riverside Trail.",
            ),
            q(
                "What is indicated about Ms. Holloway's son?",
                "He is too young to join alone.",
                "He has volunteered before.",
                "He will lead a group.",
                "He registered separately.",
                "A",
                "14 tuổi < 16, chỉ được tham gia khi có người lớn đi kèm.",
            ),
            q(
                "Did Ms. Holloway register on time?",
                "Yes, before the deadline",
                "No, after the deadline",
                "No, she has not registered",
                "Yes, on the day of the event",
                "A",
                "Đăng ký trước ngày 8/5, hạn là 10/5.",
            ),
            q(
                "Which section will Ms. Holloway most likely work in?",
                "Section A",
                "Section B",
                "Section C",
                "Section D",
                "C",
                "Chỉ rảnh sáng Chủ nhật → Section C (9 A.M.–12 P.M.).",
            ),
            q(
                "What should volunteers bring?",
                "Gloves",
                "Tools",
                "Water",
                "Trees",
                "C",
                "'Volunteers should bring water'; găng tay và dụng cụ được cấp.",
            ),
        ),
    ),
    Group(
        "TRIPLE_PASSAGE",
        "job posting, e-mail and schedule",
        (
            Passage(
                "Job posting",
                "Seasonal Customer Service Representatives - Lumina Telecom\n"
                "Lumina Telecom is hiring 40 temporary customer service representatives from November 1 to January 31 to handle increased call volume. "
                "Shifts are available in the morning, afternoon and evening. Bilingual candidates (English and Spanish) receive an extra $2 per hour. "
                "Training will take place during the last week of October.",
            ),
            Passage(
                "E-mail",
                "To: recruiting@luminatelecom.com\nFrom: Marco Santos\n"
                "Hello,\nI am interested in the seasonal customer service position. "
                "I am fluent in English and Spanish and have worked in a call center for one year. "
                "However, I am attending university classes in the mornings until December 15, so I could only work afternoons or evenings until then.\nMarco Santos",
            ),
            Passage(
                "Schedule",
                "Training Schedule - Seasonal Representatives\nGroup 1: October 27-29, 9 A.M.-1 P.M.\n"
                "Group 2: October 27-29, 2 P.M.-6 P.M.\nGroup 3: October 30-31, 5 P.M.-9 P.M.\n"
                "All new hires must complete one training group before their first shift.",
            ),
        ),
        (
            q(
                "Why is Lumina Telecom hiring?",
                "It is opening a new office.",
                "It expects more calls during a busy period.",
                "Many employees have retired.",
                "It is launching a new phone.",
                "B",
                "'to handle increased call volume'.",
            ),
            q(
                "What is suggested about Mr. Santos?",
                "He will receive higher pay per hour.",
                "He has never worked in customer service.",
                "He can only work mornings.",
                "He has finished university.",
                "A",
                "Song ngữ Anh–Tây Ban Nha → thêm $2/giờ.",
            ),
            q(
                "Until when does Mr. Santos have morning classes?",
                "October 31",
                "November 1",
                "December 15",
                "January 31",
                "C",
                "'in the mornings until December 15'.",
            ),
            q(
                "Which training group can Mr. Santos NOT attend?",
                "Group 1",
                "Group 2",
                "Group 3",
                "Any group",
                "A",
                "Group 1 học buổi sáng, trùng giờ học của anh ấy.",
            ),
            q(
                "What must all new hires do before working?",
                "Pass a language test",
                "Complete a training group",
                "Buy a headset",
                "Work a morning shift",
                "B",
                "'must complete one training group before their first shift'.",
            ),
        ),
    ),
)

EXAM = DemoExam(
    key="practice-4",
    title="[DEMO] TOEIC Reading Practice Test 4",
    part5=PART5,
    part6=PART6,
    part7=PART7,
)
