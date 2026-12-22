"""DEMO practice test 1 (original content written for this project)."""

from app.toeic.demo.model import DemoExam, Group, Passage, blank, q

PART5 = (
    q(
        "Ms. Alvarez asked the interns to send ------- weekly reports directly to the project manager.",
        "they",
        "their",
        "them",
        "theirs",
        "B",
        "Trước danh từ 'weekly reports' cần tính từ sở hữu → 'their'.",
    ),
    q(
        "The new accounting software will be installed ------- all computers in the finance department.",
        "on",
        "of",
        "at",
        "with",
        "A",
        "Cài phần mềm 'on' máy tính (install something on a computer).",
    ),
    q(
        "Because of the heavy rain, the outdoor product launch has been ------- until next Saturday.",
        "postponed",
        "postponing",
        "postpones",
        "postpone",
        "A",
        "'has been' + V3 (bị động) → 'postponed' (bị hoãn).",
    ),
    q(
        "Customers who register online before May 1 will receive a ------- discount on their first order.",
        "substance",
        "substantial",
        "substantially",
        "substantiate",
        "B",
        "Trước danh từ 'discount' cần tính từ → 'substantial' (đáng kể).",
    ),
    q(
        "The board of directors will announce the name of the new CEO ------- the end of the month.",
        "by",
        "since",
        "among",
        "upon",
        "A",
        "'by the end of the month' = trước/chậm nhất là cuối tháng.",
    ),
    q(
        "Please read the safety instructions ------- before operating the packaging machine.",
        "care",
        "careful",
        "carefully",
        "carefulness",
        "C",
        "Bổ nghĩa cho động từ 'read' cần trạng từ → 'carefully'.",
    ),
    q(
        "Mr. Okafor has worked for Sterling Freight ------- more than fifteen years.",
        "during",
        "for",
        "while",
        "about",
        "B",
        "'for + khoảng thời gian' dùng với thì hoàn thành → 'for more than fifteen years'.",
    ),
    q(
        "All employees are ------- to attend the annual training session on data security.",
        "required",
        "requiring",
        "requirement",
        "requires",
        "A",
        "Cấu trúc 'be required to do sth' = được yêu cầu làm gì.",
    ),
    q(
        "------- the shipment arrives late again, we will look for a different supplier.",
        "Unless",
        "If",
        "Although",
        "Despite",
        "B",
        "Điều kiện: NẾU lô hàng lại trễ thì sẽ tìm nhà cung cấp khác → 'If'.",
    ),
    q(
        "The marketing team has developed an ------- campaign to attract younger customers.",
        "innovate",
        "innovation",
        "innovative",
        "innovatively",
        "C",
        "Trước danh từ 'campaign' cần tính từ → 'innovative' (sáng tạo).",
    ),
    q(
        "Ms. Chen will be out of the office this week, so please direct all inquiries to ------- assistant.",
        "she",
        "her",
        "hers",
        "herself",
        "B",
        "Trước danh từ 'assistant' cần tính từ sở hữu → 'her'.",
    ),
    q(
        "The hotel offers free shuttle service ------- the airport and the convention center.",
        "between",
        "along",
        "through",
        "across",
        "A",
        "'between A and B' = giữa A và B.",
    ),
    q(
        "The report was so ------- written that the committee approved it without any changes.",
        "clear",
        "clearly",
        "clearer",
        "clearest",
        "B",
        "Bổ nghĩa cho phân từ 'written' cần trạng từ → 'clearly'.",
    ),
    q(
        "Applicants should submit a résumé ------- with two letters of recommendation.",
        "together",
        "apart",
        "aside",
        "ahead",
        "A",
        "Cụm cố định 'together with' = cùng với.",
    ),
    q(
        "Our customer service representatives are available ------- 8 A.M. to 6 P.M., Monday through Friday.",
        "at",
        "in",
        "from",
        "on",
        "C",
        "'from ... to ...' = từ ... đến ...",
    ),
    q(
        "The renovation of the main lobby is expected to be ------- by early October.",
        "complete",
        "completion",
        "completing",
        "completely",
        "A",
        "Sau 'be' cần tính từ → 'complete' (hoàn tất).",
    ),
    q(
        "Ms. Patel was promoted to regional manager ------- her excellent sales record.",
        "because",
        "due to",
        "so that",
        "even though",
        "B",
        "Sau chỗ trống là cụm danh từ → giới từ 'due to' (do, vì).",
    ),
    q(
        "Visitors must wear the identification badges ------- they receive at the reception desk.",
        "who",
        "whom",
        "which",
        "whose",
        "C",
        "Đại từ quan hệ thay cho vật 'badges', làm tân ngữ → 'which'.",
    ),
    q(
        "The company's profits rose ------- after it opened three new stores in the region.",
        "sharp",
        "sharply",
        "sharpen",
        "sharpness",
        "B",
        "Bổ nghĩa cho động từ 'rose' cần trạng từ → 'sharply' (mạnh).",
    ),
    q(
        "Before signing the contract, Mr. Ito ------- the terms with his lawyer.",
        "reviews",
        "reviewed",
        "will review",
        "has been reviewing",
        "B",
        "Hành động trong quá khứ (trước khi ký hợp đồng) → quá khứ đơn 'reviewed'.",
    ),
    q(
        "The conference room on the third floor can ------- up to forty people.",
        "accommodate",
        "accompany",
        "accomplish",
        "account",
        "A",
        "'accommodate' = chứa được (số người).",
    ),
    q(
        "Neither the manager ------- her assistant was able to attend the morning meeting.",
        "or",
        "nor",
        "and",
        "but",
        "B",
        "Cấu trúc 'neither ... nor ...'.",
    ),
    q(
        "The new policy is intended to make the hiring process more -------.",
        "efficient",
        "efficiently",
        "efficiency",
        "efficiencies",
        "A",
        "'make something + tính từ' → 'more efficient'.",
    ),
    q(
        "If you have any questions about your order, please do not hesitate to ------- us.",
        "contact",
        "contacting",
        "contacted",
        "contacts",
        "A",
        "'hesitate to + V nguyên mẫu' → 'contact'.",
    ),
    q(
        "Ms. Rivera is the most ------- candidate we have interviewed for the position so far.",
        "qualify",
        "qualified",
        "qualifying",
        "qualification",
        "B",
        "'the most + tính từ' bổ nghĩa cho 'candidate' → 'qualified' (đủ năng lực).",
    ),
    q(
        "The factory has reduced its energy use by 20 percent ------- installing solar panels.",
        "by",
        "with",
        "for",
        "from",
        "A",
        "'by + V-ing' = bằng cách làm gì.",
    ),
    q(
        "Employees who wish to take vacation in August should submit their requests ------- June 30.",
        "no later than",
        "as soon as",
        "in case of",
        "rather than",
        "A",
        "'no later than June 30' = chậm nhất là ngày 30/6.",
    ),
    q(
        "The keynote speaker's presentation was ------- informative and entertaining.",
        "either",
        "both",
        "neither",
        "whether",
        "B",
        "Cấu trúc 'both A and B'.",
    ),
    q(
        "The store will be closed on Monday ------- the national holiday.",
        "in observance of",
        "in addition to",
        "in spite of",
        "in favor of",
        "A",
        "'in observance of the holiday' = để kỷ niệm/nhân dịp ngày lễ.",
    ),
    q(
        "Mr. Haddad is responsible for ------- that all deliveries arrive on schedule.",
        "ensure",
        "ensures",
        "ensuring",
        "ensured",
        "C",
        "Sau giới từ 'for' cần V-ing → 'ensuring'.",
    ),
)

PART6 = (
    Group(
        "TEXT_COMPLETION",
        "e-mail",
        (
            Passage(
                "E-mail",
                "To: All Staff\nFrom: Grace Liu, Office Manager\nSubject: Kitchen renovation\n"
                "Beginning on Monday, the second-floor kitchen will be closed for renovation. The work {{1}} about two weeks. "
                "During this time, staff may use the kitchen on the fourth floor. {{2}}. "
                "We also ask that you remove all personal items from the refrigerator by Friday afternoon. "
                "Anything left inside will be {{3}} on Saturday morning. "
                "Thank you for your {{4}} while we improve our workplace.",
            ),
        ),
        (
            blank(
                "took",
                "is expected to take",
                "has taken",
                "was taking",
                "B",
                "Dự kiến trong tương lai → 'is expected to take'.",
            ),
            blank(
                "The new kitchen will include a second coffee machine",
                "Please keep that space clean for other employees",
                "The renovation was completed ahead of schedule",
                "Lunch will be served in the main conference room",
                "B",
                "Câu trước nói nhân viên dùng bếp tầng 4 → nhắc giữ sạch chỗ đó.",
            ),
            blank(
                "thrown away",
                "thrown out of",
                "throwing away",
                "throws away",
                "A",
                "'will be + V3' (bị động): đồ để lại sẽ bị bỏ đi → 'thrown away'.",
            ),
            blank(
                "patience",
                "patient",
                "patiently",
                "patients",
                "A",
                "Sau 'your' cần danh từ → 'patience' (sự kiên nhẫn).",
            ),
        ),
    ),
    Group(
        "TEXT_COMPLETION",
        "notice",
        (
            Passage(
                "Notice",
                "Attention Library Members\n"
                "Starting March 1, the Westbrook Public Library will extend its {{1}} hours. "
                "The library will now stay open until 9 P.M. on weekdays. "
                "This change is the result of a survey {{2}} last year, in which many members asked for later hours. "
                "{{3}}. Members can also reserve study rooms online up to one week in {{4}}.",
            ),
        ),
        (
            blank(
                "open",
                "opening",
                "opened",
                "opens",
                "B",
                "'opening hours' = giờ mở cửa (danh từ ghép).",
            ),
            blank(
                "conducted",
                "conducting",
                "conducts",
                "to conduct",
                "A",
                "Rút gọn mệnh đề bị động: 'a survey (that was) conducted' → 'conducted'.",
            ),
            blank(
                "Weekend hours will remain the same",
                "The survey was sent to all city employees",
                "Books may not be removed from the building",
                "The library was built more than fifty years ago",
                "A",
                "Đoạn nói về giờ ngày thường → bổ sung giờ cuối tuần giữ nguyên.",
            ),
            blank(
                "advance",
                "before",
                "ahead",
                "early",
                "A",
                "Cụm cố định 'in advance' = trước.",
            ),
        ),
    ),
    Group(
        "TEXT_COMPLETION",
        "letter",
        (
            Passage(
                "Letter",
                "Dear Mr. Novak,\n"
                "Thank you for your interest in the sales associate position at Harlow Furniture. "
                "We were impressed by your {{1}} in retail. "
                "We would like to invite you to an interview at our main store on Thursday, April 10, at 2 P.M. "
                "{{2}}. Please bring a copy of your résumé and a form of photo identification. "
                "If this time is not {{3}} for you, please call me at 555-0148 to arrange another day. "
                "We look forward to {{4}} you.\n"
                "Sincerely,\nMarta Jensen, Human Resources",
            ),
        ),
        (
            blank(
                "experienced",
                "experience",
                "experiencing",
                "experiences",
                "B",
                "Sau 'your' cần danh từ; 'experience in retail' = kinh nghiệm bán lẻ.",
            ),
            blank(
                "The interview will last approximately forty-five minutes",
                "Our store sells furniture made from recycled wood",
                "You have been selected for the position",
                "The store is closed on Thursdays",
                "A",
                "Thông tin bổ sung về buổi phỏng vấn → thời lượng phỏng vấn.",
            ),
            blank(
                "convenience",
                "convenient",
                "conveniently",
                "convene",
                "B",
                "Sau 'is not' cần tính từ → 'convenient' (thuận tiện).",
            ),
            blank(
                "meet",
                "meeting",
                "met",
                "be meeting",
                "B",
                "'look forward to + V-ing' → 'meeting'.",
            ),
        ),
    ),
    Group(
        "TEXT_COMPLETION",
        "article",
        (
            Passage(
                "Article",
                "Greenfield Bakery Opens Second Location\n"
                "Greenfield Bakery, a family-owned business known for its whole-grain breads, opened its second store on Elm Street last week. "
                "The new shop is twice as {{1}} as the original one on Main Street. "
                "It includes a seating area where customers can enjoy coffee and pastries. "
                "Owner Paul Greenfield said the expansion was {{2}} by growing demand. "
                '"Our customers were waiting in long lines every morning," he explained. {{3}}. '
                "The bakery plans to hire ten more employees {{4}} the end of the year.",
            ),
        ),
        (
            blank(
                "large",
                "larger",
                "largest",
                "largely",
                "A",
                "So sánh bằng 'twice as + tính từ nguyên mẫu + as' → 'large'.",
            ),
            blank(
                "driven",
                "driving",
                "drive",
                "drove",
                "A",
                "Bị động 'was driven by' = được thúc đẩy bởi.",
            ),
            blank(
                '"Now we can serve them much faster"',
                '"We will close the Main Street store soon"',
                '"Bread prices have fallen this year"',
                '"Most of our staff work part-time"',
                "A",
                "Câu trước nói khách xếp hàng dài → nay phục vụ nhanh hơn.",
            ),
            blank(
                "by",
                "until",
                "since",
                "within",
                "A",
                "'by the end of the year' = trước cuối năm.",
            ),
        ),
    ),
)

PART7 = (
    # ---- single passages (147-175)
    Group(
        "SINGLE_PASSAGE",
        "text message",
        (
            Passage(
                "Text message",
                "From: Daniel Moore (2:14 P.M.)\n"
                "Hi Sara, the client from Larkspur Design just called. Their train is delayed, so they won't arrive until 4:30. "
                "Could you move our meeting to the small conference room? The large one is booked after 4. "
                "I'll pick up the printed proposals from the copy center on my way back.",
            ),
        ),
        (
            q(
                "Why is the meeting being changed?",
                "A client will arrive late.",
                "A room is being repaired.",
                "Daniel is feeling unwell.",
                "The proposals are not ready.",
                "A",
                "'Their train is delayed, so they won't arrive until 4:30'.",
            ),
            q(
                "What will Daniel most likely do next?",
                "Call the client",
                "Book a train ticket",
                "Collect some documents",
                "Clean the conference room",
                "C",
                "'I'll pick up the printed proposals from the copy center'.",
            ),
        ),
    ),
    Group(
        "SINGLE_PASSAGE",
        "advertisement",
        (
            Passage(
                "Advertisement",
                "Spring Cleaning Special at Brightway Carpets!\n"
                "For the month of April only, Brightway Carpets will clean any two rooms for just $89. "
                "Our trained technicians use eco-friendly products that are safe for children and pets. "
                "Most carpets are dry within four hours. "
                "To book an appointment, visit www.brightwaycarpets.com or call 555-0199. "
                "Offer not valid for commercial properties.",
            ),
        ),
        (
            q(
                "What is being offered?",
                "A free carpet",
                "A discounted cleaning service",
                "A job as a technician",
                "A new cleaning product",
                "B",
                "Làm sạch 2 phòng chỉ $89 trong tháng 4 → dịch vụ giảm giá.",
            ),
            q(
                "What is NOT mentioned about the offer?",
                "It ends after April.",
                "It uses safe products.",
                "It includes a free second visit.",
                "It is not for businesses.",
                "C",
                "Không hề nhắc tới lần đến thứ hai miễn phí.",
            ),
        ),
    ),
    Group(
        "SINGLE_PASSAGE",
        "notice",
        (
            Passage(
                "Notice",
                "Parking Garage Notice\n"
                "From June 3 to June 7, Level 2 of the Fairview Office Park garage will be closed for painting. "
                "Employees who usually park on Level 2 should use Level 4 during this period. "
                "Electric vehicle charging stations on Level 1 will remain available. "
                'Please do not park in spaces marked "Visitor". Vehicles parked there without a visitor pass may be towed.',
            ),
        ),
        (
            q(
                "Why will part of the garage be closed?",
                "To install charging stations",
                "To repaint it",
                "To add more visitor spaces",
                "To repair the elevators",
                "B",
                "'closed for painting'.",
            ),
            q(
                "Where should Level 2 users park from June 3 to June 7?",
                "On Level 1",
                "On Level 3",
                "On Level 4",
                "In visitor spaces",
                "C",
                "'should use Level 4 during this period'.",
            ),
        ),
    ),
    Group(
        "SINGLE_PASSAGE",
        "table",
        (Passage("Meeting room rates", image="exam1_room_rates.png"),),
        (
            q(
                "Which room is the smallest?",
                "Willow Room",
                "Maple Room",
                "Cedar Hall",
                "Grand Ballroom",
                "A",
                "Willow Room chỉ có 12 chỗ ngồi.",
            ),
            q(
                "How much would a registered nonprofit pay to rent the Maple Room for a full day?",
                "$300",
                "$495",
                "$550",
                "$605",
                "B",
                "Giá cả ngày $550, giảm 10% cho tổ chức phi lợi nhuận → $495.",
            ),
            q(
                "What is indicated about the Grand Ballroom?",
                "It does not include Wi-Fi.",
                "It cannot be rented for half a day.",
                "It is located near the river.",
                "It must be booked five days in advance.",
                "B",
                "Cột Half day ghi 'not offered' → không cho thuê nửa ngày.",
            ),
        ),
    ),
    Group(
        "SINGLE_PASSAGE",
        "e-mail",
        (
            Passage(
                "E-mail",
                "To: Kevin Walsh <kwalsh@marlowprint.com>\n"
                "From: Irene Sato <isato@sato-events.com>\n"
                "Date: September 12\nSubject: Order #4471\n"
                "Dear Mr. Walsh,\n"
                "I received the 500 event programs this morning. Unfortunately, the date on the cover is printed as October 21 instead of October 12. "
                "Since the event is only four weeks away, I need corrected copies by October 1 at the latest. "
                "Could you please confirm that you can reprint the programs at no additional cost? "
                "I will hold on to the incorrect copies in case you need them returned.\n"
                "Best regards,\nIrene Sato",
            ),
        ),
        (
            q(
                "Why did Ms. Sato write the e-mail?",
                "To place a new order",
                "To report a printing mistake",
                "To change the event date",
                "To ask for a price list",
                "B",
                "Ngày trên bìa bị in sai.",
            ),
            q(
                "When will the event take place?",
                "On September 12",
                "On October 1",
                "On October 12",
                "On October 21",
                "C",
                "Ngày đúng là 12/10; 21/10 là ngày in sai.",
            ),
            q(
                "What does Ms. Sato offer to do?",
                "Pay for express delivery",
                "Keep the incorrect programs",
                "Design a new cover",
                "Visit the print shop",
                "B",
                "'I will hold on to the incorrect copies in case you need them returned'.",
            ),
        ),
    ),
    Group(
        "SINGLE_PASSAGE",
        "article",
        (
            Passage(
                "Article",
                "Local Firm Wins Design Award\n"
                "CARLTON - Juniper Architects, a small firm based in Carlton, has won this year's Regional Design Award for its work on the new Carlton Community Library. "
                "The judges praised the building's use of natural light and its rooftop garden, which collects rainwater for the plants inside. "
                "The firm, founded eight years ago by Lena Ortiz and Sam Becker, now employs twelve people. "
                "Ms. Ortiz said the team plans to use the prize money to offer paid internships to architecture students from Carlton University.",
            ),
        ),
        (
            q(
                "What is the article mainly about?",
                "The opening of a library",
                "An award given to a company",
                "A university's new program",
                "A gardening competition",
                "B",
                "Juniper Architects đoạt giải thiết kế.",
            ),
            q(
                "What is mentioned about the library?",
                "It was designed by students.",
                "It has a garden on the roof.",
                "It is eight years old.",
                "It employs twelve people.",
                "B",
                "'its rooftop garden'.",
            ),
            q(
                "How will the prize money be used?",
                "To open a second office",
                "To buy new equipment",
                "To pay interns",
                "To expand the library",
                "C",
                "'offer paid internships to architecture students'.",
            ),
        ),
    ),
    Group(
        "SINGLE_PASSAGE",
        "online chat discussion",
        (
            Passage(
                "Online chat",
                "Rosa Mendes [10:02]: Has anyone heard from the caterer about Friday's lunch?\n"
                "Tom Fischer [10:04]: Yes, they called yesterday. They can provide sandwiches for 40 people, but not the hot meal we asked for.\n"
                "Rosa Mendes [10:05]: That's fine. More people signed up, though. We now have 46.\n"
                "Tom Fischer [10:06]: I'll call them back and increase the order.\n"
                "Aiko Tanaka [10:08]: Don't forget that three guests need vegetarian options.\n"
                "Tom Fischer [10:09]: Got it. I'll mention that too.",
            ),
        ),
        (
            q(
                "What problem do the writers discuss?",
                "The caterer has closed.",
                "The lunch order is too small.",
                "The event has been canceled.",
                "The meeting room is too small.",
                "B",
                "Đặt cho 40 người nhưng giờ có 46 người.",
            ),
            q(
                "What did the caterer say it cannot provide?",
                "Sandwiches",
                "Vegetarian dishes",
                "A hot meal",
                "Drinks",
                "C",
                "'but not the hot meal we asked for'.",
            ),
            q(
                'At 10:09, what does Mr. Fischer mean when he writes, "Got it"?',
                "He has received the food.",
                "He understands the request.",
                "He found the guest list.",
                "He has paid the invoice.",
                "B",
                "'Got it' = đã hiểu, sẽ nhắc nhà cung cấp về món chay.",
            ),
        ),
    ),
    Group(
        "SINGLE_PASSAGE",
        "memo",
        (
            Passage(
                "Memo",
                "MEMO\nTo: Warehouse Staff\nFrom: Victor Hale, Operations Director\nRe: New scanning system\n"
                "Next week we will begin using handheld scanners to record every package that enters or leaves the warehouse. "
                "The scanners will replace the paper logs we currently use, which often contain errors. "
                "Training sessions will be held on Tuesday and Wednesday at 7 A.M. and 3 P.M. "
                "Each session lasts one hour, and every employee must attend one session. "
                "Please sign up with your shift supervisor by Monday. "
                "Employees who complete the training will receive a certificate that can be added to their personnel file.",
            ),
        ),
        (
            q(
                "What is the purpose of the memo?",
                "To introduce new equipment",
                "To announce a new supervisor",
                "To explain a delivery delay",
                "To change work shifts",
                "A",
                "Giới thiệu máy quét cầm tay mới.",
            ),
            q(
                "What problem with the current system is mentioned?",
                "It is too expensive.",
                "It often has mistakes.",
                "It is slow to install.",
                "It requires internet access.",
                "B",
                "'paper logs ... which often contain errors'.",
            ),
            q(
                "How many training sessions must each employee attend?",
                "One",
                "Two",
                "Three",
                "Four",
                "A",
                "'every employee must attend one session'.",
            ),
            q(
                "What will employees receive after the training?",
                "A bonus",
                "A new scanner",
                "A certificate",
                "An extra day off",
                "C",
                "'will receive a certificate'.",
            ),
        ),
    ),
    Group(
        "SINGLE_PASSAGE",
        "review",
        (
            Passage(
                "Customer review",
                "Hotel Bellamy - reviewed by M. Duarte\n"
                "I stayed at the Hotel Bellamy for three nights during a business trip. "
                "The location is excellent: the train station and the city's convention center are both a short walk away. "
                "My room was clean and quiet, although smaller than it looked in the photos. "
                "The breakfast buffet had a good selection, but it closed at 9 A.M., which was too early for me on the day of my late flight. "
                "Overall, I would stay here again for a short visit.",
            ),
        ),
        (
            q(
                "Why did the reviewer stay at the hotel?",
                "For a vacation",
                "For work",
                "To attend a wedding",
                "To visit family",
                "B",
                "'during a business trip'.",
            ),
            q(
                "What did the reviewer dislike about the room?",
                "Its size",
                "Its noise",
                "Its cleanliness",
                "Its view",
                "A",
                "'smaller than it looked in the photos'.",
            ),
            q(
                "What is suggested about the breakfast?",
                "It was expensive.",
                "It was not included.",
                "It ended earlier than the reviewer wanted.",
                "It had few choices.",
                "C",
                "'closed at 9 A.M., which was too early for me'.",
            ),
        ),
    ),
    Group(
        "SINGLE_PASSAGE",
        "letter",
        (
            Passage(
                "Letter",
                "Dear Valued Customer,\n"
                "Thank you for being a member of the Clearwater Fitness Club. "
                "[1] We are writing to let you know about some changes to our membership plans. "
                "Starting July 1, the monthly fee for the standard plan will increase from $35 to $39. "
                "[2] This increase will allow us to replace our older treadmills and extend our weekend hours. "
                "Members who pay for a full year in advance before June 30 will keep the current rate for twelve months. [3] "
                "If you have questions, please speak with any staff member at the front desk. [4]\n"
                "Sincerely,\nClearwater Fitness Club Management",
            ),
        ),
        (
            q(
                "What is the main purpose of the letter?",
                "To welcome a new member",
                "To announce a price change",
                "To advertise a new location",
                "To report a closure",
                "B",
                "Thông báo tăng phí thành viên.",
            ),
            q(
                "What will the club do with the extra money?",
                "Hire more trainers",
                "Buy new exercise machines",
                "Build a swimming pool",
                "Open a café",
                "B",
                "'replace our older treadmills'.",
            ),
            q(
                "How can members keep the current rate?",
                "By inviting a friend",
                "By paying for a year early",
                "By visiting on weekends",
                "By changing to a new plan",
                "B",
                "Trả trước cả năm trước 30/6 thì giữ giá cũ 12 tháng.",
            ),
            q(
                "In which of the positions marked [1], [2], [3] and [4] does the following sentence best belong? "
                '"We have not raised our prices in over five years."',
                "[1]",
                "[2]",
                "[3]",
                "[4]",
                "B",
                "Câu giải thích lý do tăng giá, đặt ngay sau thông tin tăng phí → [2].",
            ),
        ),
    ),
    # ---- double passages (176-185)
    Group(
        "DOUBLE_PASSAGE",
        "e-mail and invoice",
        (
            Passage(
                "E-mail",
                "To: Billing Department, Office Max Supply\nFrom: Laura Kim, Pinecrest Dental\nDate: November 8\n"
                "Hello,\nWe received our monthly supply order yesterday, along with invoice #2290. "
                "We ordered six boxes of printer paper, but only four arrived. However, the invoice charges us for six. "
                "Please send the missing boxes or correct the invoice. "
                "Also, we would like to add two desk lamps to next month's order.\nThank you,\nLaura Kim",
            ),
            Passage(
                "Invoice",
                "Office Max Supply - Invoice #2290\nCustomer: Pinecrest Dental\nDate shipped: November 6\n"
                "Printer paper (box) - 6 x $25.00 = $150.00\n"
                "Ink cartridges - 3 x $30.00 = $90.00\n"
                "Sticky notes (pack) - 10 x $2.00 = $20.00\n"
                "Total: $260.00\nPayment due within 30 days.",
            ),
        ),
        (
            q(
                "Why did Ms. Kim write the e-mail?",
                "To cancel an order",
                "To report a problem with a delivery",
                "To ask for a discount",
                "To request a catalog",
                "B",
                "Thiếu 2 hộp giấy nhưng vẫn bị tính tiền.",
            ),
            q(
                "When did Pinecrest Dental receive the order?",
                "On November 5",
                "On November 6",
                "On November 7",
                "On November 8",
                "C",
                "E-mail ngày 8/11 nói 'received ... yesterday' → 7/11.",
            ),
            q(
                "By how much was Pinecrest Dental overcharged?",
                "$25.00",
                "$50.00",
                "$60.00",
                "$90.00",
                "B",
                "Thiếu 2 hộp × $25 = $50.",
            ),
            q(
                "What does Ms. Kim want to order next month?",
                "Printer paper",
                "Ink cartridges",
                "Desk lamps",
                "Sticky notes",
                "C",
                "'add two desk lamps to next month's order'.",
            ),
            q(
                "What is indicated on the invoice?",
                "The order was shipped on November 8.",
                "Payment is due within a month.",
                "Shipping was free.",
                "The order included six lamps.",
                "B",
                "'Payment due within 30 days'.",
            ),
        ),
    ),
    Group(
        "DOUBLE_PASSAGE",
        "job advertisement and e-mail",
        (
            Passage(
                "Job advertisement",
                "Ridgeway Museum of Science - Weekend Tour Guide (part-time)\n"
                "We are looking for an energetic person to lead tours for school groups and families on Saturdays and Sundays. "
                "Requirements: at least one year of experience working with children; excellent public speaking skills. "
                "Knowledge of a second language is a plus. "
                "To apply, send a résumé to hr@ridgewaymuseum.org by March 15. Interviews will take place the week of March 22.",
            ),
            Passage(
                "E-mail",
                "To: hr@ridgewaymuseum.org\nFrom: Omar Siddiqui\nDate: March 10\nSubject: Weekend Tour Guide\n"
                "Dear Hiring Manager,\nI am applying for the Weekend Tour Guide position. "
                "For the past two years, I have worked as a summer camp counselor for children aged 8 to 12. "
                "I am also fluent in Arabic and French. "
                "I am currently a university student, so I am available only on weekends, which suits the position perfectly. "
                "My résumé is attached.\nSincerely,\nOmar Siddiqui",
            ),
        ),
        (
            q(
                "What is the job advertised?",
                "A full-time teacher",
                "A weekend museum guide",
                "A summer camp director",
                "A science researcher",
                "B",
                "'Weekend Tour Guide (part-time)'.",
            ),
            q(
                "What is NOT a requirement for the job?",
                "Experience with children",
                "Good speaking skills",
                "A university degree",
                "Availability on weekends",
                "C",
                "Quảng cáo không yêu cầu bằng đại học.",
            ),
            q(
                "What qualification does Mr. Siddiqui have that the museum considers a plus?",
                "He has worked at a museum.",
                "He speaks other languages.",
                "He studies science.",
                "He has a driver's license.",
                "B",
                "Quảng cáo: biết ngoại ngữ là lợi thế; ông ấy nói tiếng Ả Rập và Pháp.",
            ),
            q(
                "When did Mr. Siddiqui apply?",
                "Before the deadline",
                "On the deadline",
                "After the deadline",
                "During the interview week",
                "A",
                "Gửi ngày 10/3, hạn 15/3 → trước hạn.",
            ),
            q(
                'In the e-mail, the word "suits" in paragraph 1, line 4, is closest in meaning to',
                "dresses",
                "fits",
                "requests",
                "follows",
                "B",
                "'suits the position' = phù hợp → 'fits'.",
            ),
        ),
    ),
    # ---- triple passages (186-200)
    Group(
        "TRIPLE_PASSAGE",
        "web page, schedule and e-mail",
        (
            Passage(
                "Web page",
                "Lakeside Business Conference - Registration\n"
                "Join over 600 professionals at the Lakeside Business Conference on May 14 and 15 at the Harbor Convention Center. "
                "Early registration (until April 10): $220. Regular registration: $280. "
                "Group discount: organizations registering five or more people receive 15 percent off the total. "
                "Registration includes lunch on both days and access to all workshops.",
            ),
            Passage(
                "Schedule",
                "Workshop Schedule - Day 1 (May 14)\n"
                "9:00 A.M. Opening speech - Dr. Helen Moreau\n"
                "10:30 A.M. Room A: Digital Marketing Trends - Jonas Berg\n"
                "10:30 A.M. Room B: Managing Remote Teams - Priya Nair\n"
                "1:30 P.M. Room A: Financial Planning for Small Businesses - Carl Ostrowski\n"
                "3:00 P.M. Panel discussion: The Future of Retail",
            ),
            Passage(
                "E-mail",
                "To: info@lakesideconference.com\nFrom: Beth Jordan\nDate: April 12\n"
                "Hello,\nI registered yesterday for myself and four colleagues from Jordan & Wells Accounting. "
                "We are especially looking forward to the workshop on financial planning. "
                "However, one of my colleagues has a dairy allergy. Could you let me know whether the lunches can accommodate this? "
                "Thank you,\nBeth Jordan",
            ),
        ),
        (
            q(
                "What is included in the registration fee?",
                "Hotel accommodation",
                "Meals on both days",
                "Parking at the center",
                "A printed book",
                "B",
                "'Registration includes lunch on both days'.",
            ),
            q(
                "How much did Ms. Jordan pay per person before the group discount?",
                "$220",
                "$238",
                "$280",
                "$300",
                "C",
                "Đăng ký ngày 11/4, sau hạn đăng ký sớm (10/4) → giá thường $280.",
            ),
            q(
                "What is suggested about Jordan & Wells Accounting?",
                "It received a group discount.",
                "It is hosting the conference.",
                "It sent ten employees.",
                "It registered early.",
                "A",
                "Đăng ký 5 người (cô ấy + 4 đồng nghiệp) → được giảm 15%.",
            ),
            q(
                "Which session is Ms. Jordan's group most interested in?",
                "The 9:00 A.M. speech",
                "The workshop in Room B",
                "Mr. Ostrowski's workshop",
                "The panel discussion",
                "C",
                "Workshop về financial planning do Carl Ostrowski trình bày lúc 1:30 P.M.",
            ),
            q(
                "What does Ms. Jordan ask about?",
                "Changing a workshop",
                "Food for a colleague",
                "A refund",
                "Directions to the center",
                "B",
                "Hỏi bữa trưa có phù hợp người dị ứng sữa không.",
            ),
        ),
    ),
    Group(
        "TRIPLE_PASSAGE",
        "advertisement, order form and e-mail",
        (
            Passage(
                "Advertisement",
                "Fresh Basket Meal Kits\n"
                "Cook healthy dinners at home in 30 minutes! Each Fresh Basket kit contains fresh ingredients and easy recipes. "
                "Plans: 2 meals per week - $40; 3 meals per week - $55; 5 meals per week - $85. "
                "All deliveries arrive on Mondays. First-time customers get their first box free when they use the code FIRSTBOX.",
            ),
            Passage(
                "Order form",
                "Fresh Basket - Order Form\nCustomer: Nadia Petrova\nPlan: 3 meals per week\n"
                "Promotion code: FIRSTBOX\nDelivery address: 18 Linden Avenue, Apt. 4B\n"
                "Special instructions: Please leave the box with the building manager if I am not home.",
            ),
            Passage(
                "E-mail",
                "To: support@freshbasket.com\nFrom: Nadia Petrova\nDate: June 18\n"
                "Hello,\nI have enjoyed my first two boxes very much. "
                "However, I will be traveling for work for the next two weeks. "
                "Is it possible to pause my deliveries during that time without canceling my plan? "
                "Also, I would like to switch to the 5-meal plan when I return, since my sister will be staying with me.\n"
                "Best,\nNadia Petrova",
            ),
        ),
        (
            q(
                "What is stated about Fresh Basket?",
                "It delivers every day.",
                "Its meals take about half an hour to prepare.",
                "It sells cooking equipment.",
                "It only offers vegetarian meals.",
                "B",
                "'Cook healthy dinners at home in 30 minutes'.",
            ),
            q(
                "How much did Ms. Petrova pay for her first box?",
                "Nothing",
                "$40",
                "$55",
                "$85",
                "A",
                "Dùng mã FIRSTBOX → hộp đầu miễn phí.",
            ),
            q(
                "What does the order form indicate about Ms. Petrova?",
                "She lives in a house.",
                "She ordered five meals per week.",
                "She may not be home for deliveries.",
                "She has a food allergy.",
                "C",
                "Nhờ để hộp ở quản lý tòa nhà nếu cô ấy vắng nhà.",
            ),
            q(
                "Why will Ms. Petrova be away?",
                "She is moving.",
                "She is going on a business trip.",
                "She is visiting her sister.",
                "She is on vacation.",
                "B",
                "'traveling for work'.",
            ),
            q(
                "How much will Ms. Petrova's weekly plan cost after she returns?",
                "$40",
                "$55",
                "$85",
                "$95",
                "C",
                "Chuyển sang gói 5 bữa/tuần → $85.",
            ),
        ),
    ),
    Group(
        "TRIPLE_PASSAGE",
        "notice, e-mail and form",
        (
            Passage(
                "Notice",
                "Hartwell Tower - Elevator Maintenance\n"
                "Elevators 1 and 2 will be inspected on Saturday, October 5, from 8 A.M. to 5 P.M. "
                "Only one elevator will be out of service at a time. "
                "Tenants who are planning deliveries of large items that day should contact the building office at least 48 hours in advance to reserve the freight elevator.",
            ),
            Passage(
                "E-mail",
                "To: Building Office, Hartwell Tower\nFrom: Simon Grey, Lumen Studio (Suite 1210)\nDate: October 2\n"
                "Hello,\nOur new office furniture will be delivered on Saturday, October 5, between 10 A.M. and noon. "
                "The delivery includes six desks and a large conference table. "
                "I would like to reserve the freight elevator for that time. "
                "I have attached the delivery request form.\nThanks,\nSimon Grey",
            ),
            Passage(
                "Form",
                "Hartwell Tower - Freight Elevator Request\nTenant: Lumen Studio  Suite: 1210\n"
                "Date: October 5  Time: 10:00 A.M. - 12:00 P.M.\nItems: office furniture\n"
                "Delivery company: Swift Movers\nApproved by: R. Castillo, Building Office (October 3)",
            ),
        ),
        (
            q(
                "What will happen on October 5?",
                "The building will be closed.",
                "Elevators will be checked.",
                "A new tenant will move in.",
                "The freight elevator will be replaced.",
                "B",
                "Kiểm tra thang máy 1 và 2 ngày 5/10.",
            ),
            q(
                "What does the notice suggest about the inspection?",
                "It will last two days.",
                "One elevator will always be working.",
                "Tenants must leave the building.",
                "It will begin at noon.",
                "B",
                "'Only one elevator will be out of service at a time'.",
            ),
            q(
                "Did Mr. Grey follow the building's request?",
                "Yes, he wrote more than 48 hours in advance.",
                "No, he wrote one day before the delivery.",
                "No, he did not send a form.",
                "Yes, he called the building office.",
                "A",
                "Gửi ngày 2/10 cho việc giao hàng ngày 5/10 → trước hơn 48 giờ.",
            ),
            q(
                "What is being delivered to Lumen Studio?",
                "Computers",
                "Furniture",
                "Elevator parts",
                "Office supplies",
                "B",
                "'six desks and a large conference table'.",
            ),
            q(
                "Who approved the request?",
                "Simon Grey",
                "A delivery driver",
                "An employee of the building office",
                "The owner of Swift Movers",
                "C",
                "'Approved by: R. Castillo, Building Office'.",
            ),
        ),
    ),
)

EXAM = DemoExam(
    key="practice-1",
    title="[DEMO] TOEIC Reading Practice Test 1",
    part5=PART5,
    part6=PART6,
    part7=PART7,
)
