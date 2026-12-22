"""DEMO practice test 5 (original content written for this project)."""

from app.toeic.demo.model import DemoExam, Group, Passage, blank, q

PART5 = (
    q(
        "The software update will be installed ------- overnight to avoid disrupting work.",
        "automatic",
        "automatically",
        "automation",
        "automate",
        "B",
        "Bổ nghĩa cho 'will be installed' cần trạng từ → 'automatically'.",
    ),
    q(
        "Participants must register for the seminar ------- Friday at the latest.",
        "by",
        "until",
        "on",
        "since",
        "A",
        "'by Friday at the latest' = chậm nhất là thứ Sáu.",
    ),
    q(
        "The clinic has extended ------- hours to include Saturday mornings.",
        "its",
        "it's",
        "their",
        "his",
        "A",
        "Tính từ sở hữu cho 'the clinic' (số ít, vật) → 'its'.",
    ),
    q(
        "Ms. Laurent gave a very ------- presentation on cybersecurity risks.",
        "inform",
        "informative",
        "informatively",
        "information",
        "B",
        "Trước danh từ 'presentation' cần tính từ → 'informative'.",
    ),
    q(
        "The IT department recommends ------- your password every three months.",
        "change",
        "changing",
        "to change",
        "changed",
        "B",
        "'recommend + V-ing' → 'changing'.",
    ),
    q(
        "The training course is designed for employees ------- have little experience with spreadsheets.",
        "who",
        "which",
        "whose",
        "what",
        "A",
        "Đại từ quan hệ chỉ người làm chủ ngữ → 'who'.",
    ),
    q(
        "The new laptops are lighter, faster and ------- than the previous models.",
        "cheaper",
        "cheapest",
        "cheap",
        "more cheap",
        "A",
        "So sánh hơn với 'than' → 'cheaper'.",
    ),
    q(
        "Patients should arrive fifteen minutes before ------- appointment.",
        "they",
        "their",
        "them",
        "theirs",
        "B",
        "Trước danh từ 'appointment' cần tính từ sở hữu → 'their'.",
    ),
    q(
        "The university library provides ------- access to thousands of online journals.",
        "free",
        "freely",
        "freedom",
        "freed",
        "A",
        "Trước danh từ 'access' cần tính từ → 'free'.",
    ),
    q(
        "The workshop was ------- popular that a second session was added.",
        "so",
        "such",
        "very",
        "too",
        "A",
        "Cấu trúc 'so + tính từ + that'.",
    ),
    q(
        "Ms. Moreno ------- the online course before she applied for the promotion.",
        "had completed",
        "completes",
        "will complete",
        "is completing",
        "A",
        "Hành động xảy ra trước một hành động quá khứ khác → quá khứ hoàn thành 'had completed'.",
    ),
    q(
        "The pharmacy is located ------- the hospital's main entrance.",
        "opposite",
        "between",
        "among",
        "through",
        "A",
        "'opposite the entrance' = đối diện lối vào.",
    ),
    q(
        "Visitors are not permitted to use mobile phones ------- the laboratory.",
        "inside",
        "into",
        "onto",
        "upon",
        "A",
        "'inside the laboratory' = bên trong phòng thí nghiệm.",
    ),
    q(
        "The company's new app allows customers to track their orders in real -------.",
        "time",
        "moment",
        "period",
        "hour",
        "A",
        "Cụm cố định 'in real time' = theo thời gian thực.",
    ),
    q(
        "------- the instructor's help, Mr. Park was able to finish the project on time.",
        "With",
        "Unless",
        "Although",
        "Whether",
        "A",
        "'With + danh từ' = nhờ có (sự giúp đỡ).",
    ),
    q(
        "The data analysis team works ------- with the marketing department.",
        "close",
        "closely",
        "closeness",
        "closed",
        "B",
        "Bổ nghĩa cho 'works' cần trạng từ → 'closely' (chặt chẽ).",
    ),
    q(
        "All laboratory equipment must be ------- cleaned after each use.",
        "proper",
        "properly",
        "property",
        "propriety",
        "B",
        "Bổ nghĩa cho 'cleaned' cần trạng từ → 'properly' (đúng cách).",
    ),
    q(
        "The conference will feature speakers ------- several leading technology firms.",
        "from",
        "of",
        "to",
        "at",
        "A",
        "'speakers from firms' = diễn giả đến từ các công ty.",
    ),
    q(
        "Dr. Evans is ------- the most experienced surgeon at Lakeside Hospital.",
        "considered",
        "considering",
        "consider",
        "considerate",
        "A",
        "Bị động 'is considered (to be)' = được xem là.",
    ),
    q(
        "Students who miss more than three classes ------- not receive a certificate.",
        "will",
        "are",
        "have",
        "being",
        "A",
        "'will not receive' = sẽ không nhận.",
    ),
    q(
        "The help desk can be reached by phone ------- e-mail.",
        "or",
        "nor",
        "but",
        "so",
        "A",
        "Liệt kê lựa chọn → 'or'.",
    ),
    q(
        "The new scheduling system has made it much ------- to book meeting rooms.",
        "easier",
        "easily",
        "easy",
        "ease",
        "A",
        "'make it + tính từ so sánh' → 'easier'.",
    ),
    q(
        "The hospital is looking for nurses ------- to work night shifts.",
        "willing",
        "willingly",
        "willingness",
        "will",
        "A",
        "Rút gọn: nurses (who are) willing to → 'willing'.",
    ),
    q(
        "Please ------- the attached file and return it by the end of the day.",
        "complete",
        "completion",
        "completely",
        "completed",
        "A",
        "Câu mệnh lệnh 'Please + V nguyên mẫu' → 'complete'.",
    ),
    q(
        "The course fee covers all materials ------- the final exam.",
        "except",
        "unless",
        "beside",
        "whereas",
        "A",
        "'except' = ngoại trừ.",
    ),
    q(
        "The device's battery lasts ------- twelve hours on a single charge.",
        "approximately",
        "approximate",
        "approximation",
        "approximated",
        "A",
        "Bổ nghĩa cho số lượng 'twelve hours' → trạng từ 'approximately' (khoảng).",
    ),
    q(
        "Mr. Adeyemi was asked to ------- the new interns to the research team.",
        "introduce",
        "introduction",
        "introductory",
        "introducing",
        "A",
        "'be asked to + V nguyên mẫu' → 'introduce'.",
    ),
    q(
        "The clinic will send a text message to ------- patients the day before their appointments.",
        "remind",
        "reminder",
        "reminding",
        "reminded",
        "A",
        "'to + V nguyên mẫu' chỉ mục đích → 'remind'.",
    ),
    q(
        "The research findings will be published ------- they have been reviewed by experts.",
        "once",
        "during",
        "despite",
        "because of",
        "A",
        "'once' = một khi, sau khi (liên từ nối mệnh đề).",
    ),
    q(
        "The online course can be completed at your own -------.",
        "pace",
        "speed",
        "rate",
        "step",
        "A",
        "Cụm cố định 'at your own pace' = theo tốc độ của bạn.",
    ),
)

PART6 = (
    Group(
        "TEXT_COMPLETION",
        "e-mail",
        (
            Passage(
                "E-mail",
                "To: All Staff\nFrom: IT Support\nSubject: Password security\n"
                "To protect company data, all employees will soon be required to use two-step verification when logging in. "
                "After you enter your password, a code will be {{1}} to your mobile phone. "
                "{{2}}. The new system will be activated on October 1. "
                "Please install the authentication app {{3}} that date. If you need help, IT staff will be {{4}} in the lobby on September 28 and 29.",
            ),
        ),
        (
            blank(
                "sent",
                "sending",
                "send",
                "sends",
                "A",
                "Bị động 'will be sent' = sẽ được gửi.",
            ),
            blank(
                "You will need to enter this code to complete the login",
                "Mobile phones are not allowed in the office",
                "Passwords must contain at least four letters",
                "The company changed its phone provider last year",
                "A",
                "Giải thích bước tiếp theo sau khi nhận mã.",
            ),
            blank(
                "before",
                "after",
                "since",
                "while",
                "A",
                "Cài ứng dụng TRƯỚC ngày kích hoạt → 'before'.",
            ),
            blank(
                "available",
                "availability",
                "avail",
                "availably",
                "A",
                "Sau 'will be' cần tính từ → 'available' (có mặt để hỗ trợ).",
            ),
        ),
    ),
    Group(
        "TEXT_COMPLETION",
        "notice",
        (
            Passage(
                "Notice",
                "Free Health Screening\n"
                "Westside Medical Center will offer free blood pressure and cholesterol checks on Saturday, March 8, from 9 A.M. to 1 P.M. "
                "No appointment is {{1}}. "
                "Screenings take about ten minutes and are performed by qualified nurses. "
                "{{2}}. Participants who receive {{3}} results will be given advice on next steps. "
                "This event is part of our ongoing effort to {{4}} healthy living in the community.",
            ),
        ),
        (
            blank(
                "necessary",
                "necessarily",
                "necessity",
                "necessitate",
                "A",
                "Sau 'is' cần tính từ → 'necessary'.",
            ),
            blank(
                "For the cholesterol test, please do not eat for eight hours beforehand",
                "The medical center was built in 1985",
                "Nurses are paid on the last day of each month",
                "Saturday parking is expensive downtown",
                "A",
                "Hướng dẫn chuẩn bị cho buổi kiểm tra sức khỏe.",
            ),
            blank(
                "unusual",
                "unusually",
                "usual",
                "usually",
                "A",
                "Trước danh từ 'results' cần tính từ → 'unusual' (bất thường).",
            ),
            blank(
                "promote",
                "promotion",
                "promoting",
                "promoted",
                "A",
                "'effort to + V nguyên mẫu' → 'promote' (thúc đẩy).",
            ),
        ),
    ),
    Group(
        "TEXT_COMPLETION",
        "letter",
        (
            Passage(
                "Letter",
                "Dear Ms. Bauer,\n"
                "Congratulations! You have been accepted into the Advanced Project Management certificate program at Ridgeview College. "
                "Classes will begin on January 13 and {{1}} every Wednesday evening for twelve weeks. "
                "{{2}}. Please pay the course fee of $640 {{3}} December 20 to reserve your place. "
                "We are confident that the program will help you {{4}} your career goals.\n"
                "Sincerely,\nAdmissions Office",
            ),
        ),
        (
            blank(
                "meet",
                "met",
                "meeting",
                "will have met",
                "A",
                "Song song với 'will begin' → 'will ... meet' (nguyên mẫu).",
            ),
            blank(
                "A detailed course schedule is enclosed with this letter",
                "The college library is closed on Sundays",
                "Your application was received after the deadline",
                "Many students choose to study abroad",
                "A",
                "Thông tin bổ sung cho lịch học: kèm lịch chi tiết.",
            ),
            blank(
                "no later than",
                "rather than",
                "other than",
                "more than",
                "A",
                "'no later than December 20' = chậm nhất ngày 20/12.",
            ),
            blank(
                "achieve",
                "achievement",
                "achieving",
                "achieved",
                "A",
                "'help someone + V nguyên mẫu' → 'achieve'.",
            ),
        ),
    ),
    Group(
        "TEXT_COMPLETION",
        "article",
        (
            Passage(
                "Article",
                "Hospital Introduces Robot Delivery System\n"
                "Lakeside Hospital has begun using small robots to deliver medicine and supplies between departments. "
                "The robots travel through the hallways and even use the elevators {{1}}. "
                "Nurses say the system saves them about an hour each shift, giving them more time to care {{2}} patients. "
                "{{3}}. Hospital administrators plan to {{4}} the number of robots from six to fifteen by next summer.",
            ),
        ),
        (
            blank(
                "independently",
                "independent",
                "independence",
                "depend",
                "A",
                "Bổ nghĩa cho 'use the elevators' cần trạng từ → 'independently' (tự động, độc lập).",
            ),
            blank(
                "for",
                "with",
                "about",
                "after",
                "A",
                "Cụm 'care for patients' = chăm sóc bệnh nhân.",
            ),
            blank(
                "The robots are also used at night, when fewer staff are on duty",
                "Patients will no longer need nurses",
                "The hospital was closed for repairs last year",
                "Most medicine is delivered by mail",
                "A",
                "Bổ sung lợi ích của robot.",
            ),
            blank(
                "increase",
                "increasing",
                "increased",
                "increasingly",
                "A",
                "'plan to + V nguyên mẫu' → 'increase'.",
            ),
        ),
    ),
)

PART7 = (
    Group(
        "SINGLE_PASSAGE",
        "text message",
        (
            Passage(
                "Text message",
                "From: Dr. Ana Pereira's Office (9:02 A.M.)\n"
                "This is a reminder of your dental cleaning tomorrow, Thursday, at 10:30 A.M. "
                "Please reply YES to confirm or call 555-0190 to reschedule. Cancellations made less than 24 hours in advance may be charged a $25 fee.",
            ),
        ),
        (
            q(
                "What is the purpose of the message?",
                "To remind a patient of an appointment",
                "To advertise a new clinic",
                "To request payment",
                "To announce new hours",
                "A",
                "Nhắc lịch hẹn vệ sinh răng.",
            ),
            q(
                "What may happen if a patient cancels on the day of the appointment?",
                "The appointment will be free.",
                "A fee may be charged.",
                "The patient must visit another clinic.",
                "The dentist will call back.",
                "B",
                "Hủy trước dưới 24 giờ có thể bị tính phí $25.",
            ),
        ),
    ),
    Group(
        "SINGLE_PASSAGE",
        "advertisement",
        (
            Passage(
                "Advertisement",
                "CodeStart Online Academy\n"
                "Learn to build websites in just 10 weeks! Our beginner course covers HTML, CSS and basic JavaScript. "
                "Study whenever it suits you, with weekly video lessons and live Q&A sessions every Thursday evening. "
                "Enroll by August 15 and save $50 on the regular price of $299.",
            ),
        ),
        (
            q(
                "What does the course teach?",
                "Graphic design",
                "Website development",
                "Accounting software",
                "Mobile phone repair",
                "B",
                "Học xây dựng website.",
            ),
            q(
                "How much will a student pay if enrolling on August 10?",
                "$50",
                "$249",
                "$299",
                "$349",
                "B",
                "Đăng ký trước 15/8 → $299 − $50 = $249.",
            ),
        ),
    ),
    Group(
        "SINGLE_PASSAGE",
        "notice",
        (
            Passage(
                "Notice",
                "Library Notice\n"
                "The computer lab on the second floor will be unavailable from November 3 to November 7 while new computers are installed. "
                "During this time, students may borrow laptops from the main desk for up to three hours. "
                "A valid student ID is required.",
            ),
        ),
        (
            q(
                "Why will the computer lab be unavailable?",
                "It is being cleaned.",
                "New equipment is being installed.",
                "It is being used for exams.",
                "It is moving to another floor.",
                "B",
                "'while new computers are installed'.",
            ),
            q(
                "What do students need to borrow a laptop?",
                "A deposit",
                "A student ID",
                "A teacher's permission",
                "A reservation",
                "B",
                "'A valid student ID is required'.",
            ),
        ),
    ),
    Group(
        "SINGLE_PASSAGE",
        "e-mail",
        (
            Passage(
                "E-mail",
                "To: Samuel Ortiz\nFrom: Bright Minds Learning Center\nDate: June 2\nSubject: Your course\n"
                "Dear Mr. Ortiz,\nThank you for enrolling in Business English for Professionals. "
                "Unfortunately, our instructor for the Tuesday evening class has had to withdraw for personal reasons. "
                "We can move you to the Wednesday evening class with the same content and schedule, or give you a full refund. "
                "Please let us know your choice by June 6.\nBright Minds Learning Center",
            ),
        ),
        (
            q(
                "Why was the e-mail sent?",
                "To confirm a payment",
                "To report a change affecting a class",
                "To introduce a new course",
                "To offer a job",
                "B",
                "Giảng viên lớp tối thứ Ba rút lui.",
            ),
            q(
                "What is Mr. Ortiz offered?",
                "A free textbook",
                "A transfer to another class or his money back",
                "Private lessons",
                "A discount on a future course",
                "B",
                "Chuyển sang lớp thứ Tư hoặc hoàn tiền.",
            ),
            q(
                "By when should Mr. Ortiz reply?",
                "June 2",
                "June 4",
                "June 6",
                "June 9",
                "C",
                "'by June 6'.",
            ),
        ),
    ),
    Group(
        "SINGLE_PASSAGE",
        "article",
        (
            Passage(
                "Article",
                "Startup Develops App for Farmers\n"
                "A startup company in Greenville has developed a smartphone app that helps farmers decide when to water their crops. "
                "The app uses data from small sensors placed in the soil and combines it with local weather forecasts. "
                "Early users report saving up to 30 percent on water costs. "
                "The company's founder, Leila Haddad, grew up on a farm and created the app after seeing her parents struggle during a dry summer.",
            ),
        ),
        (
            q(
                "What does the app help farmers do?",
                "Sell their crops",
                "Decide when to water crops",
                "Find workers",
                "Buy seeds online",
                "B",
                "'decide when to water their crops'.",
            ),
            q(
                "What information does the app use?",
                "Soil sensor data and weather forecasts",
                "Satellite photos",
                "Market prices",
                "Customer reviews",
                "A",
                "Dữ liệu cảm biến đất kết hợp dự báo thời tiết.",
            ),
            q(
                "What inspired Ms. Haddad to create the app?",
                "A university project",
                "Her family's experience",
                "A government contest",
                "A request from a customer",
                "B",
                "Thấy cha mẹ khó khăn trong mùa hè khô hạn.",
            ),
        ),
    ),
    Group(
        "SINGLE_PASSAGE",
        "online chat discussion",
        (
            Passage(
                "Online chat",
                "Yuki Mori [2:00 P.M.]: The projector in Training Room 2 isn't working, and my session starts at 2:30.\n"
                "Carl Jensen [2:02 P.M.]: Did you check the cable? It sometimes comes loose.\n"
                "Yuki Mori [2:04 P.M.]: Yes, I replaced it. Still nothing.\n"
                "Carl Jensen [2:05 P.M.]: Training Room 4 is free this afternoon. I can book it for you.\n"
                "Yuki Mori [2:06 P.M.]: That would be great. I'll put a sign on the door so participants know where to go.",
            ),
        ),
        (
            q(
                "What problem does Ms. Mori have?",
                "Her session was canceled.",
                "Some equipment is not working.",
                "She cannot find the room.",
                "Participants are late.",
                "B",
                "Máy chiếu không hoạt động.",
            ),
            q(
                "What does Mr. Jensen offer to do?",
                "Repair the projector",
                "Reserve another room",
                "Lead the session",
                "Buy a new cable",
                "B",
                "'I can book it for you' (phòng 4).",
            ),
            q(
                'At 2:04 P.M., what does Ms. Mori mean when she writes, "Still nothing"?',
                "The projector still does not work.",
                "No participants have arrived.",
                "She has not received a reply.",
                "The room is still booked.",
                "A",
                "Đã thay cáp nhưng máy chiếu vẫn không chạy.",
            ),
        ),
    ),
    Group(
        "SINGLE_PASSAGE",
        "memo",
        (
            Passage(
                "Memo",
                "MEMO\nTo: Research Staff\nFrom: Dr. Helen Cho, Laboratory Director\n"
                "Our annual safety inspection will take place on April 22. Before then, please make sure that all chemicals are clearly labeled "
                "and stored in the correct cabinets. Lab coats and safety glasses must be worn at all times in the laboratory. "
                "Anyone who has not yet completed this year's online safety course must do so by April 18.",
            ),
        ),
        (
            q(
                "What is the memo about?",
                "Preparing for an inspection",
                "Hiring new researchers",
                "Moving the laboratory",
                "Ordering new chemicals",
                "A",
                "Chuẩn bị cho đợt kiểm tra an toàn.",
            ),
            q(
                "What must staff wear in the laboratory?",
                "Gloves and masks",
                "Lab coats and safety glasses",
                "Name badges",
                "Special shoes",
                "B",
                "'Lab coats and safety glasses must be worn'.",
            ),
            q(
                "What is the deadline for the online course?",
                "April 18",
                "April 20",
                "April 22",
                "April 30",
                "A",
                "'by April 18'.",
            ),
        ),
    ),
    Group(
        "SINGLE_PASSAGE",
        "web page",
        (
            Passage(
                "Web page",
                "Northbridge University - Continuing Education\n"
                "Evening and weekend courses for working adults. "
                "Courses are offered in business, computing, languages and health care. "
                "Classes are held on campus or online, and most courses can be completed in six to eight weeks. "
                "Employees of our partner companies receive a 15 percent discount. "
                "Financial aid is available for students taking two or more courses at the same time.",
            ),
        ),
        (
            q(
                "Who are the courses mainly for?",
                "High school students",
                "Working adults",
                "University professors",
                "Retired people",
                "B",
                "'for working adults'.",
            ),
            q(
                "What is NOT mentioned as a subject area?",
                "Business",
                "Computing",
                "Engineering",
                "Health care",
                "C",
                "Không nhắc tới kỹ thuật (engineering).",
            ),
            q(
                "Who can receive financial aid?",
                "Employees of partner companies",
                "Students taking at least two courses together",
                "Students who study online",
                "Students over the age of 40",
                "B",
                "'taking two or more courses at the same time'.",
            ),
        ),
    ),
    Group(
        "SINGLE_PASSAGE",
        "letter",
        (
            Passage(
                "Letter",
                "Dear Mr. Hayes,\n"
                "[1] Thank you for your recent purchase of the Vitalis Smart Watch. "
                "We have received your report that the heart-rate sensor stopped working after two weeks. [2] "
                "Since your watch is still under warranty, we will replace it free of charge. "
                "Please send it to our service center using the prepaid shipping label enclosed with this letter. [3] "
                "Your new watch will be shipped within five business days of our receiving the old one. [4]\n"
                "Sincerely,\nVitalis Customer Support",
            ),
        ),
        (
            q(
                "Why did Vitalis Customer Support write to Mr. Hayes?",
                "To respond to a problem report",
                "To advertise a new product",
                "To request a payment",
                "To cancel an order",
                "A",
                "Phản hồi báo cáo cảm biến nhịp tim bị hỏng.",
            ),
            q(
                "What is indicated about Mr. Hayes's watch?",
                "It is still under warranty.",
                "It was bought two years ago.",
                "It was damaged by water.",
                "It will be repaired in a store.",
                "A",
                "'still under warranty'.",
            ),
            q(
                "What was included with the letter?",
                "A new watch",
                "A refund check",
                "A prepaid shipping label",
                "A user manual",
                "C",
                "'prepaid shipping label enclosed'.",
            ),
            q(
                "In which of the positions marked [1], [2], [3] and [4] does the following sentence best belong? "
                '"We apologize for the inconvenience this has caused."',
                "[1]",
                "[2]",
                "[3]",
                "[4]",
                "B",
                "Ngay sau câu ghi nhận sự cố → lời xin lỗi → [2].",
            ),
        ),
    ),
    Group(
        "SINGLE_PASSAGE",
        "report summary",
        (
            Passage(
                "Report summary",
                "Employee Training Survey - Summary\n"
                "In January, 420 employees of Corvane Industries completed a survey about workplace training. "
                "Seventy-two percent said they prefer short online lessons to full-day classroom sessions. "
                "However, most employees said hands-on skills, such as operating machinery, are best learned in person. "
                "The most requested topics were data analysis, leadership and time management. "
                "Based on these results, the company will offer a mix of online and in-person training starting in April.",
            ),
        ),
        (
            q(
                "How many employees took part in the survey?",
                "72",
                "120",
                "420",
                "720",
                "C",
                "'420 employees ... completed a survey'.",
            ),
            q(
                "What did most employees say about online lessons?",
                "They are too long.",
                "They prefer them to full-day classes.",
                "They are difficult to access.",
                "They should be removed.",
                "B",
                "72% thích bài học online ngắn hơn lớp học cả ngày.",
            ),
            q(
                "Which skill is best learned in person, according to the survey?",
                "Data analysis",
                "Time management",
                "Operating machinery",
                "Writing reports",
                "C",
                "'hands-on skills, such as operating machinery'.",
            ),
            q(
                "What will the company do in April?",
                "Stop all classroom training",
                "Offer both online and in-person training",
                "Hire new trainers",
                "Repeat the survey",
                "B",
                "'a mix of online and in-person training'.",
            ),
        ),
    ),
    Group(
        "DOUBLE_PASSAGE",
        "advertisement and e-mail",
        (
            Passage(
                "Advertisement",
                "TechFix Computer Repair\nScreen replacement: from $90 | Battery replacement: $65 | Virus removal: $50 | Data recovery: from $120\n"
                "Most repairs completed within 48 hours. Students receive 10 percent off with a valid student ID. "
                "Free diagnosis for all devices.",
            ),
            Passage(
                "E-mail",
                "To: service@techfix.com\nFrom: Emily Zhou\n"
                "Hello,\nMy laptop's battery only lasts about 30 minutes now, and the computer has become very slow, so I think it may also have a virus. "
                "I am a graduate student at Kenmore University. I have an important presentation on Monday, so I need the laptop back by then. "
                "Can I bring it in on Thursday?\nEmily Zhou",
            ),
        ),
        (
            q(
                "What does TechFix offer at no charge?",
                "Battery replacement",
                "Virus removal",
                "Diagnosis",
                "Data recovery",
                "C",
                "'Free diagnosis for all devices'.",
            ),
            q(
                "Which services does Ms. Zhou most likely need?",
                "Screen and battery replacement",
                "Battery replacement and virus removal",
                "Data recovery only",
                "Virus removal and screen replacement",
                "B",
                "Pin yếu và máy chậm (nghi virus).",
            ),
            q(
                "How much will Ms. Zhou probably pay for those services?",
                "$103.50",
                "$115.00",
                "$126.50",
                "$185.00",
                "A",
                "($65 + $50) × 0,9 = $103,50 (giảm 10% cho sinh viên).",
            ),
            q(
                "Why does Ms. Zhou need her laptop by Monday?",
                "She is traveling.",
                "She has a presentation.",
                "She starts a new job.",
                "Her warranty expires.",
                "B",
                "'an important presentation on Monday'.",
            ),
            q(
                "What is suggested about Ms. Zhou's request?",
                "It can probably be completed in time.",
                "It will take at least a week.",
                "It requires sending the laptop abroad.",
                "It cannot be done.",
                "A",
                "Mang đến thứ Năm, đa số sửa trong 48 giờ → kịp trước thứ Hai.",
            ),
        ),
    ),
    Group(
        "DOUBLE_PASSAGE",
        "e-mails",
        (
            Passage(
                "E-mail 1",
                "To: All Staff\nFrom: Wellness Committee\nSubject: Step challenge\n"
                "Join our four-week step challenge starting May 5! Form teams of four and track your daily steps using any fitness app. "
                "The team with the highest average steps per person will win a catered lunch. "
                "Every participant who walks at least 8,000 steps a day on average will receive a water bottle. Sign up by April 30.",
            ),
            Passage(
                "E-mail 2",
                "To: Wellness Committee\nFrom: Rafael Costa\n"
                "Hi,\nMy team would like to join the step challenge. Our members are Rafael Costa, Lin Wu and Sarah Patel. "
                "We are still looking for a fourth person; could you help us find one? "
                "Also, I will be on vacation from May 12 to May 16. Will that affect my results?\nRafael",
            ),
        ),
        (
            q(
                "How long will the challenge last?",
                "One week",
                "Two weeks",
                "Four weeks",
                "Eight weeks",
                "C",
                "'four-week step challenge'.",
            ),
            q(
                "What will the winning team receive?",
                "Water bottles",
                "A catered lunch",
                "Fitness trackers",
                "Gift cards",
                "B",
                "'will win a catered lunch'.",
            ),
            q(
                "What does Mr. Costa ask the committee to do?",
                "Extend the deadline",
                "Find another team member",
                "Change the prize",
                "Provide a fitness app",
                "B",
                "Nhờ tìm thành viên thứ tư.",
            ),
            q(
                "Why is Mr. Costa concerned?",
                "He will be away during the challenge.",
                "He does not have a phone.",
                "His team is too large.",
                "He missed the deadline.",
                "A",
                "Đi nghỉ 12–16/5, trong thời gian thử thách.",
            ),
            q(
                "How many people are currently on Mr. Costa's team?",
                "Two",
                "Three",
                "Four",
                "Five",
                "B",
                "Có 3 người, đang tìm người thứ tư.",
            ),
        ),
    ),
    Group(
        "TRIPLE_PASSAGE",
        "web page, e-mail and form",
        (
            Passage(
                "Web page",
                "Northgate Business Institute - Spring Workshops\n"
                "Negotiation Skills - Tuesday, May 6\nProject Budgeting - Tuesday, May 13\nLeading Remote Teams - Tuesday, May 20\n"
                "All workshops run from 9 A.M. to 4 P.M. and cost $150 each. "
                "Participants who attend all three workshops receive a certificate in Business Leadership. "
                "Companies may request an invoice instead of paying by credit card.",
            ),
            Passage(
                "E-mail",
                "To: Daniela Ortiz\nFrom: Kevin Brooks, Fernhill Logistics\n"
                "Hi Daniela,\nAs we discussed, the company will pay for you to attend two of the spring workshops at Northgate. "
                "Since you will manage our new team in Denver, I suggest the one on leading remote teams. "
                "The second choice is up to you. Please ask Northgate to send the invoice to me.\nKevin",
            ),
            Passage("Registration form", image="exam5_registration_form.png"),
        ),
        (
            q(
                "What is true about all the workshops?",
                "They are held online.",
                "They cost the same amount.",
                "They take place on Mondays.",
                "They last half a day.",
                "B",
                "Mỗi workshop đều $150.",
            ),
            q(
                "Why does Mr. Brooks recommend a particular workshop?",
                "It is the cheapest.",
                "It relates to Ms. Ortiz's new responsibilities.",
                "It includes a certificate.",
                "He will teach it.",
                "B",
                "Cô sẽ quản lý đội mới ở Denver (làm việc từ xa).",
            ),
            q(
                "Which workshop did Ms. Ortiz choose herself?",
                "Negotiation Skills",
                "Project Budgeting",
                "Leading Remote Teams",
                "Business Leadership",
                "A",
                "Workshop do cô tự chọn (ngoài Leading Remote Teams) là Negotiation Skills.",
            ),
            q(
                "Will Ms. Ortiz receive a certificate?",
                "Yes, because she registered early.",
                "No, because she is not attending all three workshops.",
                "Yes, because her company paid.",
                "No, because she paid by credit card.",
                "B",
                "Chỉ đăng ký 2/3 workshop → không đủ điều kiện.",
            ),
            q(
                "What does Ms. Ortiz mention on the form?",
                "She needs a vegetarian lunch.",
                "She may leave one workshop early.",
                "She will bring a colleague.",
                "She wants to pay by card.",
                "B",
                "'I may need to leave the May 20 session one hour early'.",
            ),
        ),
    ),
    Group(
        "TRIPLE_PASSAGE",
        "article, e-mail and schedule",
        (
            Passage(
                "Article",
                "City Launches Free Digital Skills Program\n"
                "The city of Port Haven has launched a free program to help residents improve their computer skills. "
                "Classes cover topics such as using e-mail, online banking and video calls. "
                "The program is aimed especially at older adults and job seekers. "
                "Classes are held at three public libraries, and laptops are provided for participants who do not have one.",
            ),
            Passage(
                "E-mail",
                "To: digitalskills@porthaven.gov\nFrom: Margaret Lowe\n"
                "Hello,\nI am 68 years old and would like to learn how to make video calls so that I can talk with my grandchildren overseas. "
                "I live near the Eastside Library and do not drive. I am free on weekday mornings. Is there a suitable class?\nMargaret Lowe",
            ),
            Passage(
                "Schedule",
                "Digital Skills Classes - March\n"
                "Central Library: E-mail Basics - Mon. & Wed., 10 A.M.\n"
                "Eastside Library: Video Calls Made Easy - Tue. & Thu., 10 A.M.\n"
                "Eastside Library: Online Banking - Sat., 2 P.M.\n"
                "Harbor Library: Job Search Online - Mon. & Wed., 6 P.M.",
            ),
        ),
        (
            q(
                "What is the purpose of the program?",
                "To sell computers",
                "To improve residents' computer skills",
                "To build new libraries",
                "To train librarians",
                "B",
                "Nâng cao kỹ năng máy tính cho cư dân.",
            ),
            q(
                "What is mentioned about laptops?",
                "Participants must bring their own.",
                "They are available for those who need them.",
                "They are for sale at the libraries.",
                "They are only for job seekers.",
                "B",
                "'laptops are provided for participants who do not have one'.",
            ),
            q(
                "Why does Ms. Lowe want to take a class?",
                "To find a job",
                "To talk to family members abroad",
                "To manage her bank account",
                "To start a business",
                "B",
                "Gọi video với cháu ở nước ngoài.",
            ),
            q(
                "Which class is most suitable for Ms. Lowe?",
                "E-mail Basics",
                "Video Calls Made Easy",
                "Online Banking",
                "Job Search Online",
                "B",
                "Thư viện Eastside, sáng thứ Ba & thứ Năm, đúng nhu cầu.",
            ),
            q(
                "What is suggested about the Harbor Library class?",
                "It is held in the evening.",
                "It is for older adults only.",
                "It is not free.",
                "It meets on Saturdays.",
                "A",
                "Lớp Job Search Online lúc 6 P.M. → buổi tối.",
            ),
        ),
    ),
    Group(
        "TRIPLE_PASSAGE",
        "notice, e-mail and invoice",
        (
            Passage(
                "Notice",
                "Greenway Medical Group - New Patient Portal\n"
                "Starting July 1, patients can book appointments, view test results and pay bills through our new online portal. "
                "Patients who pay their bills online within 14 days will receive a 5 percent discount. "
                "Paper bills will still be mailed on request.",
            ),
            Passage(
                "E-mail",
                "To: billing@greenwaymedical.com\nFrom: Thomas Reyes\nDate: July 20\n"
                "Hello,\nI tried to pay my bill through the new portal, but I could not log in because I never received the activation e-mail. "
                "My bill is for my visit on July 10. Could you resend the e-mail? I would like to pay online to get the discount.\nThomas Reyes",
            ),
            Passage(
                "Invoice",
                "Greenway Medical Group - Patient Invoice\nPatient: Thomas Reyes\nDate of visit: July 10\nInvoice date: July 12\n"
                "General consultation: $140.00\nBlood test: $60.00\nTotal: $200.00\n"
                "Online payment discount (if paid within 14 days of invoice date): 5%",
            ),
        ),
        (
            q(
                "What can patients do with the new portal?",
                "Order medicine",
                "View test results",
                "Talk with a doctor by video",
                "Change their insurance",
                "B",
                "'view test results'.",
            ),
            q(
                "What problem does Mr. Reyes have?",
                "He was charged twice.",
                "He cannot access the portal.",
                "He lost his invoice.",
                "He missed his appointment.",
                "B",
                "Không đăng nhập được vì chưa nhận e-mail kích hoạt.",
            ),
            q(
                "By when must Mr. Reyes pay online to get the discount?",
                "July 12",
                "July 20",
                "July 26",
                "August 10",
                "C",
                "Giảm giá nếu trả trong 14 ngày kể từ ngày hóa đơn 12/7 → hạn 26/7.",
            ),
            q(
                "How much will Mr. Reyes pay if he receives the discount?",
                "$140.00",
                "$190.00",
                "$195.00",
                "$200.00",
                "B",
                "$200 giảm 5% = $190.",
            ),
            q(
                "What did Mr. Reyes receive during his visit?",
                "A blood test",
                "An X-ray",
                "A vaccination",
                "Surgery",
                "A",
                "Hóa đơn có mục 'Blood test'.",
            ),
        ),
    ),
)

EXAM = DemoExam(
    key="practice-5",
    title="[DEMO] TOEIC Reading Practice Test 5",
    part5=PART5,
    part6=PART6,
    part7=PART7,
)
