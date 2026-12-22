"""DEMO practice test 2 (original content written for this project)."""

from app.toeic.demo.model import DemoExam, Group, Passage, blank, q

PART5 = (
    q(
        "Passengers are reminded to keep ------- luggage with them at all times.",
        "they",
        "their",
        "them",
        "themselves",
        "B",
        "Trước danh từ 'luggage' cần tính từ sở hữu → 'their'.",
    ),
    q(
        "The flight to Singapore was delayed ------- poor weather conditions.",
        "because of",
        "even if",
        "so that",
        "whereas",
        "A",
        "Sau chỗ trống là cụm danh từ 'poor weather conditions' → 'because of'.",
    ),
    q(
        "Guests can request a late check-out ------- the front desk staff.",
        "from",
        "over",
        "beyond",
        "toward",
        "A",
        "'request something from someone' = yêu cầu ai đó.",
    ),
    q(
        "The tour guide spoke ------- enough for everyone in the large group to hear.",
        "loud",
        "loudly",
        "louder",
        "loudest",
        "B",
        "Bổ nghĩa cho động từ 'spoke' cần trạng từ → 'loudly'.",
    ),
    q(
        "Seaview Resort was ------- rated as the best family hotel on the coast.",
        "recent",
        "recently",
        "recentness",
        "more recent",
        "B",
        "Bổ nghĩa cho 'rated' cần trạng từ → 'recently'.",
    ),
    q(
        "All rental cars must be returned with a full tank of fuel, ------- a refueling fee will be charged.",
        "or",
        "and",
        "so",
        "yet",
        "A",
        "'..., or ...' = nếu không thì sẽ bị tính phí.",
    ),
    q(
        "Ms. Brandt booked a window seat because she wanted to ------- the view during the flight.",
        "enjoy",
        "enjoys",
        "enjoying",
        "enjoyment",
        "A",
        "'want to + V nguyên mẫu' → 'enjoy'.",
    ),
    q(
        "The museum offers guided tours in five languages, ------- Spanish and Japanese.",
        "include",
        "including",
        "included",
        "inclusion",
        "B",
        "'including' = bao gồm (giới thiệu ví dụ).",
    ),
    q(
        "The new train line will ------- reduce travel time between the two cities.",
        "significant",
        "significance",
        "significantly",
        "signify",
        "C",
        "Bổ nghĩa cho động từ 'reduce' cần trạng từ → 'significantly'.",
    ),
    q(
        "Travelers ------- passports expire within six months may be refused entry.",
        "who",
        "whose",
        "which",
        "whom",
        "B",
        "'whose passports' = có hộ chiếu (sở hữu).",
    ),
    q(
        "The hotel restaurant is open to the public, not ------- to guests staying at the hotel.",
        "only",
        "just as",
        "even",
        "quite",
        "A",
        "'not only to guests' = không chỉ dành cho khách lưu trú.",
    ),
    q(
        "Ticket prices for the summer festival will increase ------- 10 percent next year.",
        "by",
        "at",
        "in",
        "of",
        "A",
        "'increase by + mức tăng' → 'by 10 percent'.",
    ),
    q(
        "The airline apologized for the ------- caused by the cancellation.",
        "inconvenient",
        "inconvenience",
        "inconveniently",
        "inconvenienced",
        "B",
        "Sau 'the' cần danh từ → 'inconvenience' (sự bất tiện).",
    ),
    q(
        "Mr. Lee prefers to travel by train ------- it allows him to work during the trip.",
        "because",
        "despite",
        "unless",
        "instead of",
        "A",
        "Mệnh đề chỉ lý do → 'because'.",
    ),
    q(
        "Please present your boarding pass ------- requested by airport staff.",
        "whenever",
        "whatever",
        "however",
        "wherever",
        "A",
        "'whenever requested' = bất cứ khi nào được yêu cầu.",
    ),
    q(
        "The city has ------- more bicycle lanes to encourage residents to cycle to work.",
        "construct",
        "constructed",
        "constructing",
        "construction",
        "B",
        "'has + V3' (hiện tại hoàn thành) → 'constructed'.",
    ),
    q(
        "Room rates at the Pinewood Inn are ------- lower in winter than in summer.",
        "consider",
        "considerable",
        "considerably",
        "consideration",
        "C",
        "Bổ nghĩa cho tính từ so sánh 'lower' cần trạng từ → 'considerably'.",
    ),
    q(
        "The cruise ship will stop at four ports ------- its ten-day journey.",
        "during",
        "while",
        "among",
        "until",
        "A",
        "'during + danh từ' = trong suốt (hành trình).",
    ),
    q(
        "Travelers should arrive at the airport at least two hours before ------- flight departs.",
        "they",
        "their",
        "theirs",
        "them",
        "B",
        "Trước danh từ 'flight' cần tính từ sở hữu → 'their'.",
    ),
    q(
        "The conference organizers have arranged ------- transportation from the hotel to the venue.",
        "complimentary",
        "compliment",
        "complimenting",
        "compliments",
        "A",
        "Trước danh từ cần tính từ; 'complimentary' = miễn phí.",
    ),
    q(
        "Because the bridge is being repaired, drivers are advised to take an ------- route.",
        "alternate",
        "alternately",
        "alternation",
        "alternated",
        "A",
        "Trước danh từ 'route' cần tính từ → 'alternate route' (đường thay thế).",
    ),
    q(
        "The travel agency ------- customized trips for more than twenty years.",
        "has organized",
        "organizes",
        "will organize",
        "is organizing",
        "A",
        "'for more than twenty years' → hiện tại hoàn thành 'has organized'.",
    ),
    q(
        "Hikers must register at the visitor center ------- entering the national park.",
        "before",
        "while",
        "since",
        "after",
        "A",
        "Đăng ký TRƯỚC KHI vào công viên → 'before'.",
    ),
    q(
        "The hotel's new spa is expected to attract ------- visitors during the off-season.",
        "addition",
        "additional",
        "additionally",
        "add",
        "B",
        "Trước danh từ 'visitors' cần tính từ → 'additional'.",
    ),
    q(
        "If the bus ------- on time, we will reach the stadium before the game starts.",
        "leaves",
        "left",
        "will leave",
        "had left",
        "A",
        "Câu điều kiện loại 1: If + hiện tại đơn → 'leaves'.",
    ),
    q(
        "Passengers traveling with pets must notify the airline at least 48 hours in -------.",
        "advance",
        "front",
        "ahead",
        "prior",
        "A",
        "Cụm cố định 'in advance'.",
    ),
    q(
        "The guidebook provides ------- information about local restaurants and attractions.",
        "detail",
        "detailed",
        "detailing",
        "details",
        "B",
        "Trước danh từ 'information' cần tính từ → 'detailed'.",
    ),
    q(
        "The tour was canceled because ------- people had signed up for it.",
        "too few",
        "too little",
        "so much",
        "very many",
        "A",
        "'people' là danh từ đếm được → 'too few' (quá ít).",
    ),
    q(
        "The front desk is staffed ------- the clock, so guests can check in at any time.",
        "around",
        "about",
        "over",
        "past",
        "A",
        "'around the clock' = suốt ngày đêm (24/7).",
    ),
    q(
        "Ms. Ramos will ------- the travel arrangements for the sales team's trip to Toronto.",
        "handle",
        "handles",
        "handled",
        "handling",
        "A",
        "Sau 'will' cần động từ nguyên mẫu → 'handle'.",
    ),
)

PART6 = (
    Group(
        "TEXT_COMPLETION",
        "notice",
        (
            Passage(
                "Notice",
                "Notice to Passengers\n"
                "Due to track maintenance, trains on the Blue Line will not run between Central Station and Harbor Park this weekend. "
                "Free shuttle buses will {{1}} passengers between these stations every fifteen minutes. "
                "{{2}}. Passengers should allow an extra thirty minutes for their journey. "
                "Normal service will {{3}} on Monday morning. We apologize for any {{4}} this may cause.",
            ),
        ),
        (
            blank(
                "carry",
                "carrying",
                "carried",
                "carries",
                "A",
                "Sau 'will' cần động từ nguyên mẫu → 'carry'.",
            ),
            blank(
                "Shuttle stops are marked with yellow signs outside each station",
                "Ticket prices will be reduced next month",
                "The Blue Line opened twenty years ago",
                "Trains on the Red Line are often crowded",
                "A",
                "Câu trước nói về xe buýt đưa đón → bổ sung vị trí điểm đón.",
            ),
            blank(
                "resume",
                "remain",
                "return to",
                "restore",
                "A",
                "'service will resume' = dịch vụ sẽ hoạt động lại.",
            ),
            blank(
                "delays",
                "delay",
                "delayed",
                "delaying",
                "A",
                "'any + danh từ'; 'delays this may cause' = sự chậm trễ.",
            ),
        ),
    ),
    Group(
        "TEXT_COMPLETION",
        "e-mail",
        (
            Passage(
                "E-mail",
                "To: Paolo Ricci\nFrom: Reservations, Hotel Valmont\nSubject: Your reservation\n"
                "Dear Mr. Ricci,\nThank you for choosing the Hotel Valmont. We are pleased to {{1}} your reservation for a deluxe room from May 3 to May 6. "
                "Your room includes a daily breakfast buffet, which is served in the Garden Room. "
                "{{2}}. Check-in begins at 3 P.M. If you expect to arrive {{3}} than 10 P.M., please let us know so that we can hold your room. "
                "We look forward to {{4}} you.",
            ),
        ),
        (
            blank(
                "confirm",
                "confirming",
                "confirmed",
                "confirmation",
                "A",
                "'be pleased to + V nguyên mẫu' → 'confirm'.",
            ),
            blank(
                "Breakfast is available from 6:30 to 10:30 A.M.",
                "The Garden Room is closed for renovation",
                "Your flight has been rescheduled",
                "Parking is not available downtown",
                "A",
                "Ngay sau câu về bữa sáng → giờ phục vụ bữa sáng.",
            ),
            blank(
                "later",
                "lately",
                "latest",
                "late",
                "A",
                "So sánh hơn với 'than' → 'later'.",
            ),
            blank(
                "welcome",
                "welcoming",
                "welcomed",
                "be welcomed",
                "B",
                "'look forward to + V-ing' → 'welcoming'.",
            ),
        ),
    ),
    Group(
        "TEXT_COMPLETION",
        "advertisement",
        (
            Passage(
                "Advertisement",
                "Explore the Coast with Blue Wave Kayak Tours!\n"
                "Paddle past sea caves and quiet beaches on one of our guided tours. "
                "No experience is necessary; our guides will teach you everything you need to know {{1}} we leave the shore. "
                "All equipment, including life jackets, is {{2}}. "
                "{{3}}. Tours depart daily at 9 A.M. and 2 P.M. from May to September. "
                "Groups of eight or more receive a 15 percent {{4}}.",
            ),
        ),
        (
            blank(
                "before",
                "after",
                "until",
                "unless",
                "A",
                "Hướng dẫn TRƯỚC KHI rời bờ → 'before'.",
            ),
            blank(
                "provide",
                "provided",
                "providing",
                "provider",
                "B",
                "Bị động 'is provided' = được cung cấp.",
            ),
            blank(
                "Tours may be canceled if the sea is too rough",
                "Kayaks are also available for purchase online",
                "Our office moved to a new building last year",
                "Most guests arrive by train",
                "A",
                "Đang nói về lịch tour → bổ sung điều kiện hủy do thời tiết.",
            ),
            blank(
                "discount",
                "discounted",
                "discounting",
                "discounts",
                "A",
                "'a 15 percent + danh từ số ít' → 'discount'.",
            ),
        ),
    ),
    Group(
        "TEXT_COMPLETION",
        "article",
        (
            Passage(
                "Article",
                "Airport Opens New Terminal\n"
                "Westport International Airport officially opened its new Terminal C on Tuesday. "
                "The terminal can handle up to five million passengers a year, which will {{1}} reduce crowding in the older terminals. "
                "It features self-service check-in machines and a {{2}} security area. "
                "{{3}}. Airport director Hannah Byrne said the project was completed {{4}} budget and two months ahead of schedule.",
            ),
        ),
        (
            blank(
                "great",
                "greatly",
                "greater",
                "greatness",
                "B",
                "Bổ nghĩa cho động từ 'reduce' cần trạng từ → 'greatly'.",
            ),
            blank(
                "spacious",
                "space",
                "spaciously",
                "spaces",
                "A",
                "Trước danh từ 'security area' cần tính từ → 'spacious' (rộng rãi).",
            ),
            blank(
                "Several restaurants and shops will open there next month",
                "The airport was closed for a week",
                "Passengers complained about the long flights",
                "The old terminals will be used for cargo only",
                "A",
                "Tiếp tục mô tả tiện ích của nhà ga mới.",
            ),
            blank(
                "under",
                "below",
                "beneath",
                "lower",
                "A",
                "Cụm cố định 'under budget' = dưới mức ngân sách.",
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
                "From: Kenji Watanabe (7:48 A.M.)\n"
                "Good morning, Ms. Hollis. I'm your driver from Citylink Cars. I'm waiting outside the hotel's main entrance in a silver van. "
                "Traffic to the airport is heavy this morning, so we should leave within the next ten minutes.",
            ),
        ),
        (
            q(
                "Who is Mr. Watanabe?",
                "A hotel receptionist",
                "A driver",
                "A pilot",
                "A travel agent",
                "B",
                "'I'm your driver from Citylink Cars'.",
            ),
            q(
                "Why does Mr. Watanabe want to leave soon?",
                "The van is low on fuel.",
                "The road to the airport is busy.",
                "The hotel entrance will close.",
                "Ms. Hollis's flight was moved earlier.",
                "B",
                "'Traffic to the airport is heavy'.",
            ),
        ),
    ),
    Group(
        "SINGLE_PASSAGE",
        "notice",
        (
            Passage(
                "Notice",
                "Pool Closure\n"
                "The rooftop pool at the Grandview Hotel will be closed from Monday, August 4, to Thursday, August 7, for cleaning and repairs. "
                "During this time, guests may use the indoor pool at our partner facility, the Oakdale Sports Club, free of charge. "
                "Please show your room key at the club's reception desk. We are sorry for the inconvenience.",
            ),
        ),
        (
            q(
                "Why will the pool be closed?",
                "For a private event",
                "For maintenance",
                "Because of bad weather",
                "Because of a staff shortage",
                "B",
                "'for cleaning and repairs'.",
            ),
            q(
                "What must guests do to use the Oakdale Sports Club?",
                "Pay a small fee",
                "Make a reservation",
                "Show their room key",
                "Bring a guest pass",
                "C",
                "'Please show your room key at the club's reception desk'.",
            ),
        ),
    ),
    Group(
        "SINGLE_PASSAGE",
        "timetable",
        (Passage("Ferry timetable", image="exam2_ferry_timetable.png"),),
        (
            q(
                "What time does the last ferry arrive at Dunmore Bay?",
                "4:15 P.M.",
                "6:45 P.M.",
                "7:30 P.M.",
                "8:15 P.M.",
                "C",
                "Chuyến 6:00 P.M. đến Dunmore Bay lúc 7:30 P.M.",
            ),
            q(
                "Which ferry does NOT continue to Dunmore Bay?",
                "The 9:00 A.M. ferry",
                "The 12:15 P.M. ferry",
                "The 3:30 P.M. ferry",
                "The 6:00 P.M. ferry",
                "C",
                "Chuyến 3:30 P.M. 'ends at Kestrel Island'.",
            ),
            q(
                "What is indicated about bicycles?",
                "They require a special ticket.",
                "They are not allowed on the earliest ferry.",
                "They can be rented on board.",
                "They are allowed only on weekends.",
                "B",
                "Không được mang xe đạp lên chuyến 6:45 A.M.",
            ),
        ),
    ),
    Group(
        "SINGLE_PASSAGE",
        "e-mail",
        (
            Passage(
                "E-mail",
                "To: Customer Service, Skyline Airways\nFrom: Rachel Owens\nDate: March 22\nSubject: Missing bag\n"
                "Hello,\nI flew from Denver to Boston on flight SK 208 yesterday, but my suitcase did not arrive. "
                "I filed a report at the baggage office (reference number BOS-5512) before leaving the airport. "
                "The suitcase is dark green with a red ribbon tied to the handle. "
                "I am staying at the Harborside Hotel until March 27, so please deliver it there if it is found. "
                "My mobile number is 555-0173.\nRachel Owens",
            ),
        ),
        (
            q(
                "When did Ms. Owens travel to Boston?",
                "On March 20",
                "On March 21",
                "On March 22",
                "On March 27",
                "B",
                "E-mail ngày 22/3, nói 'yesterday' → 21/3.",
            ),
            q(
                "What is suggested about Ms. Owens?",
                "She has already reported the problem.",
                "She lost her mobile phone.",
                "She lives in Boston.",
                "She missed her flight.",
                "A",
                "Đã khai báo tại quầy hành lý (mã BOS-5512).",
            ),
            q(
                "What does Ms. Owens ask the airline to do?",
                "Refund her ticket",
                "Send the bag to her hotel",
                "Call the hotel manager",
                "Change her flight",
                "B",
                "'please deliver it there if it is found'.",
            ),
        ),
    ),
    Group(
        "SINGLE_PASSAGE",
        "brochure",
        (
            Passage(
                "Brochure",
                "Old Town Walking Tour\n"
                "Discover 400 years of history on our two-hour walking tour of Brenton's Old Town. "
                "Tours start at the clock tower in Market Square at 10 A.M. and 3 P.M. every day except Tuesday. "
                "Highlights include the Merchant's House, the original city walls and St. Anne's Bridge. "
                "Tickets cost $18 for adults and $9 for children under 12. "
                "Comfortable shoes are recommended, as some streets are steep and uneven.",
            ),
        ),
        (
            q(
                "Where does the tour begin?",
                "At the Merchant's House",
                "At the city walls",
                "At the clock tower",
                "At St. Anne's Bridge",
                "C",
                "'start at the clock tower in Market Square'.",
            ),
            q(
                "On which day is the tour NOT offered?",
                "Monday",
                "Tuesday",
                "Saturday",
                "Sunday",
                "B",
                "'every day except Tuesday'.",
            ),
        ),
    ),
    Group(
        "SINGLE_PASSAGE",
        "online chat discussion",
        (
            Passage(
                "Online chat",
                "Lucia Ferraro [3:10 P.M.]: The client wants to move the site visit in Milan from Thursday to Wednesday.\n"
                "Ben Clarke [3:11 P.M.]: That's a problem. Our flight leaves Wednesday afternoon.\n"
                "Lucia Ferraro [3:12 P.M.]: Could we take the morning flight instead?\n"
                "Ben Clarke [3:14 P.M.]: I just checked. There are still seats on the 7 A.M. flight, but it costs $120 more per ticket.\n"
                "Lucia Ferraro [3:15 P.M.]: I'll ask Martin if the budget allows it.\n"
                "Ben Clarke [3:16 P.M.]: OK. Let me know before 5 so I can book it today.",
            ),
        ),
        (
            q(
                "Why do the writers need to change their plans?",
                "Their flight was canceled.",
                "A meeting date was changed.",
                "Their hotel is fully booked.",
                "The client is ill.",
                "B",
                "Khách hàng dời buổi khảo sát sang thứ Tư.",
            ),
            q(
                "What is suggested about the 7 A.M. flight?",
                "It is fully booked.",
                "It is more expensive.",
                "It arrives on Thursday.",
                "It departs from another city.",
                "B",
                "'costs $120 more per ticket'.",
            ),
            q(
                "Who most likely is Martin?",
                "A client",
                "A pilot",
                "A person who approves spending",
                "A hotel manager",
                "C",
                "Hỏi Martin xem ngân sách có cho phép không.",
            ),
        ),
    ),
    Group(
        "SINGLE_PASSAGE",
        "article",
        (
            Passage(
                "Article",
                "Small Towns See Tourism Boom\n"
                "More travelers are choosing small towns over big cities, according to a report released last week by the National Tourism Board. "
                "Visits to towns with fewer than 20,000 residents rose by 18 percent last year. "
                "The report says that travelers are attracted by lower prices, local food and outdoor activities. "
                "However, some towns are struggling to keep up. In Fernvale, for example, the number of hotel rooms has not changed in ten years, "
                "and visitors often have to stay in nearby cities. The town council is now offering tax benefits to companies that build new hotels.",
            ),
        ),
        (
            q(
                "What is the article mainly about?",
                "Rising hotel prices in big cities",
                "Growing interest in visiting small towns",
                "A new national park",
                "A tourism board election",
                "B",
                "Du khách chọn thị trấn nhỏ nhiều hơn.",
            ),
            q(
                "By how much did visits to small towns increase?",
                "10 percent",
                "18 percent",
                "20 percent",
                "25 percent",
                "B",
                "'rose by 18 percent last year'.",
            ),
            q(
                "What problem does Fernvale have?",
                "It has too few hotel rooms.",
                "It is hard to reach by car.",
                "Its prices are too high.",
                "It has no restaurants.",
                "A",
                "Số phòng khách sạn không tăng trong 10 năm, khách phải ở thành phố lân cận.",
            ),
            q(
                "What is Fernvale's town council doing?",
                "Building a new road",
                "Encouraging hotel construction",
                "Raising local taxes",
                "Closing some attractions",
                "B",
                "Ưu đãi thuế cho công ty xây khách sạn mới.",
            ),
        ),
    ),
    Group(
        "SINGLE_PASSAGE",
        "letter",
        (
            Passage(
                "Letter",
                "Dear Mr. Abara,\n"
                "Thank you for your recent stay at the Lindenhof Hotel. We were sorry to read in your feedback that the air conditioning in your room was not working properly. "
                "Our maintenance team has since replaced the unit. "
                "As an apology, we would like to offer you a free night on your next visit. "
                "Simply mention the code LIND-2041 when you make your reservation. This offer is valid until December 31.\n"
                "Sincerely,\nAnnika Vogel, Guest Relations Manager",
            ),
        ),
        (
            q(
                "Why did Ms. Vogel write the letter?",
                "To respond to a complaint",
                "To confirm a reservation",
                "To advertise a new hotel",
                "To request payment",
                "A",
                "Phản hồi góp ý về máy lạnh hỏng.",
            ),
            q(
                "What has the hotel done?",
                "Moved Mr. Abara to a new room",
                "Replaced some equipment",
                "Refunded Mr. Abara's payment",
                "Hired a new manager",
                "B",
                "'Our maintenance team has since replaced the unit'.",
            ),
            q(
                "What is Mr. Abara offered?",
                "A discount on meals",
                "A room upgrade",
                "A free night's stay",
                "A gift card",
                "C",
                "'a free night on your next visit'.",
            ),
        ),
    ),
    Group(
        "SINGLE_PASSAGE",
        "web page",
        (
            Passage(
                "Web page",
                "Rentwise Car Rental - Frequently Asked Questions\n"
                "Q: What do I need to rent a car?\nA: A valid driver's license held for at least one year and a credit card in the driver's name.\n"
                "Q: Can I return the car to a different location?\nA: Yes. One-way rentals are available between all our city branches for an extra fee of $40.\n"
                "Q: Is there a mileage limit?\nA: Rentals of three days or longer include unlimited mileage. Shorter rentals include 200 miles per day.\n"
                "Q: What happens if I return the car late?\nA: A grace period of 30 minutes is allowed. After that, an additional day will be charged.",
            ),
        ),
        (
            q(
                "What is required to rent a car?",
                "A passport",
                "A credit card",
                "Two years of driving experience",
                "A local address",
                "B",
                "'a credit card in the driver's name'.",
            ),
            q(
                "How much does it cost to return a car to a different branch?",
                "Nothing",
                "$30",
                "$40",
                "$200",
                "C",
                "'for an extra fee of $40'.",
            ),
            q(
                "What is true about a five-day rental?",
                "It includes unlimited mileage.",
                "It costs $40 extra.",
                "It must be paid in cash.",
                "It allows 200 miles per day.",
                "A",
                "Thuê từ 3 ngày trở lên không giới hạn số dặm.",
            ),
        ),
    ),
    Group(
        "SINGLE_PASSAGE",
        "memo",
        (
            Passage(
                "Memo",
                "MEMO\nTo: All Employees\nFrom: Travel Office\nSubject: Updated travel policy\n"
                "[1] Effective immediately, all business trips must be booked through our new online travel portal. "
                "The portal automatically shows flights and hotels that meet company price limits. [2] "
                "Employees who book outside the portal will need written approval from their department head. "
                "Receipts for meals and taxis must still be submitted within ten days of returning from a trip. [3] "
                "A short video explaining how to use the portal is available on the company intranet. [4]",
            ),
        ),
        (
            q(
                "What is the purpose of the memo?",
                "To announce a change in booking procedures",
                "To introduce a new travel agent",
                "To reduce the number of trips",
                "To explain a new pay system",
                "A",
                "Mọi chuyến công tác phải đặt qua cổng trực tuyến mới.",
            ),
            q(
                "What must employees do if they do not use the portal?",
                "Pay for the trip themselves",
                "Get written permission",
                "Travel by train only",
                "Contact the airline directly",
                "B",
                "'will need written approval from their department head'.",
            ),
            q(
                "Within how many days must receipts be submitted?",
                "Five",
                "Seven",
                "Ten",
                "Thirty",
                "C",
                "'within ten days of returning'.",
            ),
            q(
                "In which of the positions marked [1], [2], [3] and [4] does the following sentence best belong? "
                '"This will make it easier to stay within the budget."',
                "[1]",
                "[2]",
                "[3]",
                "[4]",
                "B",
                "Ngay sau câu cổng hiển thị chuyến bay/khách sạn trong giới hạn giá → [2].",
            ),
        ),
    ),
    Group(
        "DOUBLE_PASSAGE",
        "advertisement and e-mail",
        (
            Passage(
                "Advertisement",
                "Mountain View Lodge - Winter Packages\n"
                "Weekend Escape: 2 nights, breakfast included - $260 per room\n"
                "Ski Week: 5 nights, breakfast and lift passes included - $780 per room\n"
                "Family Fun: 3 nights, breakfast and one sleigh ride - $420 per room\n"
                "All packages are available from December 1 to March 15. Book before November 1 and receive a free dinner for two.",
            ),
            Passage(
                "E-mail",
                "To: bookings@mountainviewlodge.com\nFrom: Carla Mendes\nDate: October 20\n"
                "Hello,\nI would like to book the package that includes lift passes for my husband and me, arriving on February 9. "
                "We are both experienced skiers. Could you also tell me whether the lodge offers equipment rental, or should we bring our own skis? "
                "Thank you,\nCarla Mendes",
            ),
        ),
        (
            q(
                "What do all the packages include?",
                "Lift passes",
                "Breakfast",
                "A sleigh ride",
                "Dinner",
                "B",
                "Cả ba gói đều có bữa sáng.",
            ),
            q(
                "Which package does Ms. Mendes want to book?",
                "Weekend Escape",
                "Ski Week",
                "Family Fun",
                "A custom package",
                "B",
                "Gói có vé cáp treo (lift passes) là Ski Week.",
            ),
            q(
                "How many nights will Ms. Mendes most likely stay?",
                "Two",
                "Three",
                "Five",
                "Seven",
                "C",
                "Ski Week = 5 đêm.",
            ),
            q(
                "What will Ms. Mendes probably receive?",
                "A free dinner",
                "A room upgrade",
                "Free ski lessons",
                "A discount on lift passes",
                "A",
                "Đặt ngày 20/10, trước 1/11 → được tặng bữa tối cho hai người.",
            ),
            q(
                "What does Ms. Mendes ask about?",
                "Airport transportation",
                "Renting equipment",
                "Ski lessons for children",
                "Changing her dates",
                "B",
                "Hỏi về việc thuê dụng cụ trượt tuyết.",
            ),
        ),
    ),
    Group(
        "DOUBLE_PASSAGE",
        "e-mails",
        (
            Passage(
                "E-mail 1",
                "To: Fiona Grant\nFrom: Eastline Rail Customer Care\nDate: April 3\n"
                "Dear Ms. Grant,\nWe are sorry that your train from Leeds to London on March 30 arrived 75 minutes late. "
                "Under our Delay Repay program, passengers receive 50 percent of the ticket price for delays of 30 to 59 minutes and 100 percent for delays of 60 minutes or more. "
                "To claim, please reply with a photo of your ticket within 28 days of travel.\nEastline Rail Customer Care",
            ),
            Passage(
                "E-mail 2",
                "To: Eastline Rail Customer Care\nFrom: Fiona Grant\nDate: April 5\n"
                "Hello,\nThank you for your message. I have attached a photo of my ticket, which cost $64. "
                "I would prefer to receive the refund as a travel voucher rather than to my bank account, as I travel with Eastline every month.\n"
                "Fiona Grant",
            ),
        ),
        (
            q(
                "Why did Eastline Rail contact Ms. Grant?",
                "To confirm a booking",
                "To explain a compensation program",
                "To announce a new route",
                "To request payment",
                "B",
                "Giải thích chương trình Delay Repay.",
            ),
            q(
                "How much will Ms. Grant most likely receive?",
                "$0",
                "$32",
                "$64",
                "$128",
                "C",
                "Trễ 75 phút (≥ 60 phút) → hoàn 100% giá vé $64.",
            ),
            q(
                "What did Ms. Grant include with her reply?",
                "A bank statement",
                "A photo of her ticket",
                "A letter from her employer",
                "A new travel schedule",
                "B",
                "'attached a photo of my ticket'.",
            ),
            q(
                "What is suggested about Ms. Grant?",
                "She travels by train regularly.",
                "She missed her train.",
                "She lives in London.",
                "She works for Eastline Rail.",
                "A",
                "'I travel with Eastline every month'.",
            ),
            q(
                "By when must passengers submit a claim?",
                "Within 7 days",
                "Within 14 days",
                "Within 28 days",
                "Within 60 days",
                "C",
                "'within 28 days of travel'.",
            ),
        ),
    ),
    Group(
        "TRIPLE_PASSAGE",
        "itinerary, e-mail and receipt",
        (
            Passage(
                "Itinerary",
                "Itinerary for: Mr. David Osei - Sales Conference, Lisbon\n"
                "June 10: Depart New York 6:30 P.M. (flight TA 412)\n"
                "June 11: Arrive Lisbon 7:05 A.M.; check in at Hotel Alfama\n"
                "June 12-13: Conference sessions, Lisbon Congress Center\n"
                "June 14: Depart Lisbon 11:40 A.M. (flight TA 415)",
            ),
            Passage(
                "E-mail",
                "To: David Osei\nFrom: Mei Lin, Travel Office\nDate: June 6\n"
                "Hi David,\nThe conference organizers have added a client dinner on the evening of June 14. "
                "I have changed your return flight to June 15 at the same time and extended your hotel stay by one night. "
                "Your updated itinerary is attached. Please keep all receipts for meals, since the company will reimburse them.\nMei",
            ),
            Passage(
                "Receipt",
                "Hotel Alfama - Guest Receipt\nGuest: David Osei\nArrival: June 11  Departure: June 15\n"
                "Room (4 nights x $150): $600.00\nRestaurant (June 12): $38.00\nLaundry service: $15.00\nTotal: $653.00",
            ),
        ),
        (
            q(
                "Why is Mr. Osei traveling to Lisbon?",
                "To attend a conference",
                "To open an office",
                "To interview candidates",
                "To take a vacation",
                "A",
                "Hội nghị bán hàng tại Lisbon.",
            ),
            q(
                "Why was the itinerary changed?",
                "A flight was canceled.",
                "An event was added.",
                "The hotel was fully booked.",
                "The conference was postponed.",
                "B",
                "Thêm bữa tối với khách hàng ngày 14/6.",
            ),
            q(
                "When will Mr. Osei most likely leave Lisbon?",
                "June 14 at 11:40 A.M.",
                "June 14 at 6:30 P.M.",
                "June 15 at 11:40 A.M.",
                "June 15 at 7:05 A.M.",
                "C",
                "Đổi sang 15/6 'at the same time' (11:40 A.M.).",
            ),
            q(
                "How many nights did Mr. Osei stay at the hotel?",
                "Three",
                "Four",
                "Five",
                "Six",
                "B",
                "Hóa đơn: 4 nights (11–15/6).",
            ),
            q(
                "Which charge on the receipt will the company most likely reimburse as a meal?",
                "$600.00",
                "$38.00",
                "$15.00",
                "$653.00",
                "B",
                "Chi phí nhà hàng ($38) là bữa ăn được công ty hoàn tiền.",
            ),
        ),
    ),
    Group(
        "TRIPLE_PASSAGE",
        "web page, review and response",
        (
            Passage(
                "Web page",
                "Seabreeze Bike Rentals\nCity bikes: $12 per day | Electric bikes: $30 per day | Child seats: $5 per day\n"
                "Helmets and locks are included free of charge. Open daily 8 A.M. - 7 P.M. at 22 Pier Road. "
                "Reservations are recommended on weekends from June to August.",
            ),
            Passage(
                "Review",
                "Rated 3 out of 5 - posted by T. Nakamura, July 14\n"
                "We rented two electric bikes and a child seat on a Saturday. The bikes were in great condition, and the staff were friendly. "
                "However, we had not made a reservation, and we waited almost an hour for bikes to become available. "
                "Also, the child seat was not included in the price shown at the counter, which surprised us.",
            ),
            Passage(
                "Response",
                "Response from Seabreeze Bike Rentals, July 16\n"
                "Dear T. Nakamura, thank you for your feedback. We are sorry about the wait. "
                "Saturdays in July are our busiest days, which is why we suggest booking ahead. "
                "We have also added a clearer price sign at the counter. Please accept a 20 percent discount on your next rental.",
            ),
        ),
        (
            q(
                "What is included at no extra cost?",
                "Child seats",
                "Electric bikes",
                "Helmets",
                "Guided tours",
                "C",
                "'Helmets and locks are included free of charge'.",
            ),
            q(
                "How much did T. Nakamura's group pay per day?",
                "$35",
                "$60",
                "$65",
                "$70",
                "C",
                "2 xe điện × $30 + ghế trẻ em $5 = $65.",
            ),
            q(
                "Why did T. Nakamura's group have to wait?",
                "The shop opened late.",
                "They did not book in advance.",
                "The bikes needed repairs.",
                "A staff member was absent.",
                "B",
                "'we had not made a reservation'.",
            ),
            q(
                "What change has the shop made?",
                "It extended its hours.",
                "It lowered its prices.",
                "It improved a price display.",
                "It bought more electric bikes.",
                "C",
                "'added a clearer price sign at the counter'.",
            ),
            q(
                "What does the shop offer T. Nakamura?",
                "A refund",
                "A free helmet",
                "A discount",
                "A free tour",
                "C",
                "'a 20 percent discount on your next rental'.",
            ),
        ),
    ),
    Group(
        "TRIPLE_PASSAGE",
        "announcement, schedule and e-mail",
        (
            Passage(
                "Announcement",
                "Harbor City Food Festival - September 20-21\n"
                "More than 60 local restaurants will offer tasting plates at Riverside Park. "
                "Entry is free, and tasting tickets cost $3 each. "
                "Volunteers are needed to help with setup, information booths and cleanup. Volunteers receive a festival T-shirt and ten free tasting tickets.",
            ),
            Passage(
                "Schedule",
                "Volunteer Shifts\nSetup: Friday, Sept. 19, 4 P.M. - 8 P.M.\n"
                "Information booth: Saturday or Sunday, 11 A.M. - 3 P.M.\n"
                "Cleanup: Sunday, Sept. 21, 6 P.M. - 9 P.M.\n"
                "Volunteers must attend a 30-minute orientation on Thursday, Sept. 18, at 6 P.M.",
            ),
            Passage(
                "E-mail",
                "To: volunteers@harborfoodfest.org\nFrom: Ahmed Karimi\nDate: September 2\n"
                "Hello,\nI would like to volunteer at the festival. I work on weekdays until 6:30 P.M., so I can only help on the weekend during the day. "
                "I speak English and Farsi, which may be useful for answering visitors' questions.\nAhmed Karimi",
            ),
        ),
        (
            q(
                "What is indicated about the festival?",
                "It charges an entrance fee.",
                "It takes place in a park.",
                "It lasts one week.",
                "It is only for restaurant owners.",
                "B",
                "Tổ chức tại Riverside Park.",
            ),
            q(
                "What do volunteers receive?",
                "A payment of $3 per hour",
                "Free tasting tickets",
                "A free meal at a restaurant",
                "A parking pass",
                "B",
                "Áo thun và 10 vé nếm thử miễn phí.",
            ),
            q(
                "Which shift is Mr. Karimi most likely to work?",
                "Setup",
                "Information booth",
                "Cleanup",
                "Orientation",
                "B",
                "Chỉ rảnh ban ngày cuối tuần → quầy thông tin 11 A.M.–3 P.M.",
            ),
            q(
                "What problem might Mr. Karimi have?",
                "He cannot attend the orientation on time.",
                "He does not speak English.",
                "He lives far from the park.",
                "He is not available on weekends.",
                "A",
                "Làm việc đến 6:30 P.M. ngày thường, mà buổi định hướng là thứ Năm 6 P.M.",
            ),
            q(
                "Why does Mr. Karimi mention the languages he speaks?",
                "To apply for a paid job",
                "To show he could help visitors",
                "To request a translator",
                "To explain a delay",
                "B",
                "'may be useful for answering visitors' questions'.",
            ),
        ),
    ),
)

EXAM = DemoExam(
    key="practice-2",
    title="[DEMO] TOEIC Reading Practice Test 2",
    part5=PART5,
    part6=PART6,
    part7=PART7,
)
