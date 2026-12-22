"""DEMO practice test 3 (original content written for this project)."""

from app.toeic.demo.model import DemoExam, Group, Passage, blank, q

PART5 = (
    q(
        "The store manager ------- the new display before the store opened this morning.",
        "arranged",
        "arranges",
        "arranging",
        "arrangement",
        "A",
        "'before the store opened this morning' → quá khứ đơn 'arranged'.",
    ),
    q(
        "Customers can return any item ------- 30 days of purchase with a receipt.",
        "within",
        "among",
        "along",
        "upon",
        "A",
        "'within 30 days' = trong vòng 30 ngày.",
    ),
    q(
        "The factory's new machines produce parts more ------- than the old ones.",
        "accurate",
        "accurately",
        "accuracy",
        "accurateness",
        "B",
        "Bổ nghĩa cho động từ 'produce' cần trạng từ → 'accurately'.",
    ),
    q(
        "Dalton Electronics reported a ------- increase in sales during the holiday season.",
        "notice",
        "noticeable",
        "noticeably",
        "noticing",
        "B",
        "Trước danh từ 'increase' cần tính từ → 'noticeable' (đáng chú ý).",
    ),
    q(
        "The shipment of winter coats is ------- to arrive at the warehouse on Friday.",
        "schedule",
        "scheduled",
        "scheduling",
        "schedules",
        "B",
        "'be scheduled to do sth' = được lên lịch làm gì.",
    ),
    q(
        "All price tags must be updated ------- the sale begins on Saturday.",
        "before",
        "during",
        "since",
        "despite",
        "A",
        "Cập nhật TRƯỚC KHI đợt giảm giá bắt đầu → 'before'.",
    ),
    q(
        "The company's chief financial officer will present the annual budget to the -------.",
        "shareholders",
        "shareholding",
        "shares",
        "shared",
        "A",
        "Sau 'the' cần danh từ chỉ người nhận → 'shareholders' (cổ đông).",
    ),
    q(
        "Ms. Kowalski is ------- for training all new cashiers.",
        "responsible",
        "responsibility",
        "responsibly",
        "respond",
        "A",
        "'be responsible for' = chịu trách nhiệm về.",
    ),
    q(
        "Sales of the new phone were lower than expected, ------- the marketing team changed its strategy.",
        "so",
        "but",
        "or",
        "nor",
        "A",
        "Kết quả: doanh số thấp NÊN đổi chiến lược → 'so'.",
    ),
    q(
        "The production line was stopped ------- because of a power failure.",
        "brief",
        "briefly",
        "briefing",
        "briefed",
        "B",
        "Bổ nghĩa cho 'was stopped' cần trạng từ → 'briefly' (trong thời gian ngắn).",
    ),
    q(
        "Each employee receives a 20 percent discount on items ------- in the store.",
        "sell",
        "sold",
        "selling",
        "sale",
        "B",
        "Rút gọn mệnh đề bị động: items (that are) sold → 'sold'.",
    ),
    q(
        "The bank will review your loan application and ------- you within five business days.",
        "notify",
        "notifies",
        "notified",
        "notification",
        "A",
        "Song song với 'will review' → 'will notify' (nguyên mẫu).",
    ),
    q(
        "The supplier offered a lower price ------- we agreed to sign a two-year contract.",
        "if",
        "unless",
        "although",
        "whereas",
        "A",
        "Điều kiện: giá thấp hơn NẾU ký hợp đồng 2 năm → 'if'.",
    ),
    q(
        "Mr. Diallo has been working on the inventory report ------- nine o'clock.",
        "since",
        "for",
        "from",
        "during",
        "A",
        "'since + mốc thời gian' với hiện tại hoàn thành tiếp diễn.",
    ),
    q(
        "The new packaging is lighter and more ------- than the previous design.",
        "durable",
        "durably",
        "durability",
        "duration",
        "A",
        "So sánh với tính từ 'more durable' (bền hơn).",
    ),
    q(
        "Please keep the receipt ------- you need to exchange the product later.",
        "in case",
        "as if",
        "so as",
        "even",
        "A",
        "'in case' = phòng khi.",
    ),
    q(
        "Our sales representatives visit ------- clients at least once a month.",
        "they",
        "their",
        "them",
        "themselves",
        "B",
        "Trước danh từ 'clients' cần tính từ sở hữu → 'their'.",
    ),
    q(
        "The quality inspector found ------- defects in the latest batch of products.",
        "few",
        "little",
        "much",
        "less",
        "A",
        "'defects' là danh từ đếm được số nhiều → 'few'.",
    ),
    q(
        "The marketing budget was ------- reduced to cover the cost of new equipment.",
        "temporary",
        "temporarily",
        "temporariness",
        "temporal",
        "B",
        "Bổ nghĩa cho 'was reduced' cần trạng từ → 'temporarily'.",
    ),
    q(
        "Retail stores in the mall will stay open ------- 10 P.M. during December.",
        "until",
        "by",
        "within",
        "toward",
        "A",
        "Mở cửa ĐẾN 10 giờ tối → 'until' (kéo dài đến).",
    ),
    q(
        "The board approved the ------- of a new distribution center in the south.",
        "construct",
        "construction",
        "constructive",
        "constructively",
        "B",
        "Sau 'the' cần danh từ → 'construction'.",
    ),
    q(
        "Ms. Yamada, ------- department exceeded its sales target, was given an award.",
        "who",
        "whose",
        "which",
        "that",
        "B",
        "'whose department' = phòng ban của bà ấy (sở hữu).",
    ),
    q(
        "Before the product launch, the team ------- several customer surveys.",
        "conducted",
        "conducts",
        "will conduct",
        "conducting",
        "A",
        "Hành động xảy ra trước sự kiện trong quá khứ → 'conducted'.",
    ),
    q(
        "The store offers free delivery on orders of $50 -------.",
        "or more",
        "at most",
        "or less",
        "in total",
        "A",
        "'orders of $50 or more' = đơn hàng từ 50 đô trở lên.",
    ),
    q(
        "The financial report was ------- reviewed by an outside accounting firm.",
        "thorough",
        "thoroughly",
        "thoroughness",
        "more thorough",
        "B",
        "Bổ nghĩa cho 'reviewed' cần trạng từ → 'thoroughly' (kỹ lưỡng).",
    ),
    q(
        "Customers have praised the new model for its ------- design.",
        "attract",
        "attraction",
        "attractive",
        "attractively",
        "C",
        "Trước danh từ 'design' cần tính từ → 'attractive'.",
    ),
    q(
        "The warehouse will be closed for inventory counting ------- Monday and Tuesday.",
        "on",
        "at",
        "in",
        "to",
        "A",
        "Trước ngày trong tuần dùng 'on'.",
    ),
    q(
        "The company plans to ------- its product line to include kitchen appliances.",
        "expand",
        "expansion",
        "expansive",
        "expanding",
        "A",
        "'plan to + V nguyên mẫu' → 'expand' (mở rộng).",
    ),
    q(
        "Mr. Russo could not attend the meeting, so he asked a colleague to take notes on ------- behalf.",
        "he",
        "his",
        "him",
        "himself",
        "B",
        "Cụm 'on his behalf' = thay mặt anh ấy.",
    ),
    q(
        "Profits have risen steadily ------- the company began selling its products online.",
        "since",
        "until",
        "before",
        "while",
        "A",
        "'since + mệnh đề quá khứ' với hiện tại hoàn thành → 'since'.",
    ),
)

PART6 = (
    Group(
        "TEXT_COMPLETION",
        "e-mail",
        (
            Passage(
                "E-mail",
                "To: Store Managers\nFrom: Regional Office\nSubject: Spring inventory\n"
                "The annual spring inventory count will take place on the evening of March 28. "
                "All stores will close two hours {{1}} than usual that day. "
                "Managers should {{2}} that enough staff are scheduled to complete the count. "
                "{{3}}. Count sheets must be sent to the regional office by noon on March 29. "
                "Thank you for your {{4}}.",
            ),
        ),
        (
            blank(
                "earlier",
                "early",
                "earliest",
                "more early",
                "A",
                "So sánh hơn với 'than' → 'earlier'.",
            ),
            blank(
                "ensure",
                "ensuring",
                "ensured",
                "ensures",
                "A",
                "Sau 'should' cần động từ nguyên mẫu → 'ensure'.",
            ),
            blank(
                "Employees who help will be paid for the extra hours",
                "The store will reopen in April",
                "Customers prefer to shop in the evening",
                "New cash registers were installed last year",
                "A",
                "Nói về nhân viên tham gia kiểm kê → được trả lương giờ làm thêm.",
            ),
            blank(
                "cooperation",
                "cooperate",
                "cooperative",
                "cooperatively",
                "A",
                "Sau 'your' cần danh từ → 'cooperation' (sự hợp tác).",
            ),
        ),
    ),
    Group(
        "TEXT_COMPLETION",
        "announcement",
        (
            Passage(
                "Announcement",
                "Northfield Hardware Grand Reopening\n"
                "After three months of renovation, Northfield Hardware will reopen its doors on Saturday, June 7. "
                "The store now has a larger garden center and a {{1}} tool rental department. "
                "{{2}}. The first 100 customers will receive a free set of gardening gloves. "
                "In addition, all paint will be {{3}} 25 percent off through June 15. "
                "We look forward to {{4}} you at the new Northfield Hardware!",
            ),
        ),
        (
            blank(
                "new",
                "newly",
                "newer",
                "news",
                "A",
                "Trước danh từ 'tool rental department' cần tính từ → 'new'.",
            ),
            blank(
                "Store hours have also been extended until 9 P.M.",
                "The store was founded in a small garage",
                "Some products are no longer available online",
                "The renovation cost less than expected",
                "A",
                "Liệt kê điểm mới sau khi cải tạo → giờ mở cửa kéo dài.",
            ),
            blank(
                "at", "on", "by", "for", "A", "Cụm 'at 25 percent off' = giảm giá 25%."
            ),
            blank(
                "see",
                "seeing",
                "seen",
                "be seen",
                "B",
                "'look forward to + V-ing' → 'seeing'.",
            ),
        ),
    ),
    Group(
        "TEXT_COMPLETION",
        "letter",
        (
            Passage(
                "Letter",
                "Dear Ms. Harper,\n"
                "Thank you for your order of 200 ceramic mugs. Unfortunately, our supplier has informed us that the blue glaze you selected is {{1}} out of stock. "
                "We can ship the mugs in green or white immediately. {{2}}, we can wait for the blue glaze, which should arrive in about three weeks. "
                "{{3}}. Please let us know which option you {{4}} by Friday.\n"
                "Sincerely,\nThomas Reid, Customer Service",
            ),
        ),
        (
            blank(
                "current",
                "currently",
                "currency",
                "currents",
                "B",
                "Bổ nghĩa cho 'out of stock' cần trạng từ → 'currently' (hiện đang).",
            ),
            blank(
                "Alternatively",
                "Therefore",
                "Similarly",
                "In fact",
                "A",
                "Đưa ra phương án khác → 'Alternatively' (hoặc là).",
            ),
            blank(
                "Either way, the price of your order will not change",
                "The mugs were designed by a local artist",
                "Our factory is closed on weekends",
                "Your previous order was delivered on time",
                "A",
                "Sau khi nêu 2 lựa chọn → dù chọn cách nào giá cũng không đổi.",
            ),
            blank(
                "prefer",
                "preferring",
                "preference",
                "preferable",
                "A",
                "Mệnh đề 'which option you + động từ' → 'prefer'.",
            ),
        ),
    ),
    Group(
        "TEXT_COMPLETION",
        "article",
        (
            Passage(
                "Article",
                "Local Factory Cuts Waste\n"
                "Ashford Textiles has reduced the amount of fabric it throws away by nearly 40 percent in the past year. "
                "The company now {{1}} leftover fabric to a nearby workshop that makes bags and cushions. "
                '"We used to send several tons of material to landfills every month," said production manager Elena Ruiz. {{2}}. '
                "The program has also created six new jobs at the workshop. Ashford plans to {{3}} a similar program at its second factory {{4}} next spring.",
            ),
        ),
        (
            blank(
                "sends",
                "sent",
                "sending",
                "has sent",
                "A",
                "'now' + thói quen hiện tại → hiện tại đơn 'sends'.",
            ),
            blank(
                '"Now most of it is turned into useful products"',
                '"Our sales have fallen this year"',
                '"We will move the factory next month"',
                '"Cotton prices are very high"',
                "A",
                "Đối lập với trước đây đổ bỏ → nay biến thành sản phẩm hữu ích.",
            ),
            blank(
                "introduce",
                "introduction",
                "introductory",
                "introduced",
                "A",
                "'plan to + V nguyên mẫu' → 'introduce'.",
            ),
            blank(
                "starting",
                "started",
                "starts",
                "to start",
                "A",
                "'starting next spring' = bắt đầu từ mùa xuân tới.",
            ),
        ),
    ),
)

PART7 = (
    Group(
        "SINGLE_PASSAGE",
        "coupon",
        (
            Passage(
                "Coupon",
                "Harvest Market - Save $10!\n"
                "Get $10 off any purchase of $60 or more. Valid at all Harvest Market locations until October 31. "
                "Not valid on gift cards or alcohol. Limit one coupon per customer per visit. Must be presented at the time of purchase.",
            ),
        ),
        (
            q(
                "What is the minimum purchase needed to use the coupon?",
                "$10",
                "$31",
                "$50",
                "$60",
                "D",
                "'any purchase of $60 or more'.",
            ),
            q(
                "What is NOT a condition of the coupon?",
                "It expires at the end of October.",
                "It cannot be used for gift cards.",
                "It is valid only online.",
                "It can be used once per visit.",
                "C",
                "Không có điều kiện chỉ dùng online.",
            ),
        ),
    ),
    Group(
        "SINGLE_PASSAGE",
        "text message",
        (
            Passage(
                "Text message",
                "From: Priya Raman (11:20 A.M.)\n"
                "Hi Josh, the delivery truck from Polar Foods just arrived, but two boxes of frozen vegetables are damaged. "
                "I'm taking photos now. Can you call their office and ask them to send replacements before the dinner rush? "
                "The rest of the order looks fine.",
            ),
        ),
        (
            q(
                "Where do the writers most likely work?",
                "At a restaurant",
                "At a farm",
                "At a shipping company",
                "At a camera store",
                "A",
                "Nhận hàng thực phẩm, lo trước giờ cao điểm bữa tối → nhà hàng.",
            ),
            q(
                "What does Ms. Raman ask Josh to do?",
                "Take photos",
                "Contact a supplier",
                "Return the whole order",
                "Prepare dinner",
                "B",
                "Gọi văn phòng Polar Foods xin hàng thay thế.",
            ),
        ),
    ),
    Group(
        "SINGLE_PASSAGE",
        "chart",
        (Passage("Sales chart", image="exam3_sales_chart.png"),),
        (
            q(
                "In which quarter were sales the lowest?",
                "Q1",
                "Q2",
                "Q3",
                "Q4",
                "A",
                "Q1 = 42 nghìn sản phẩm, thấp nhất.",
            ),
            q(
                "What is suggested about the fourth quarter?",
                "Sales fell compared with Q3.",
                "A special promotion affected sales.",
                "The online store was closed.",
                "Prices were increased.",
                "B",
                "Ghi chú: Q4 có chương trình khuyến mãi dịp lễ.",
            ),
        ),
    ),
    Group(
        "SINGLE_PASSAGE",
        "e-mail",
        (
            Passage(
                "E-mail",
                "To: All Sales Staff\nFrom: Andrea Bassi, Sales Director\nDate: January 9\nSubject: Last year's results\n"
                "Dear team,\nI am happy to share that our online sales reached a record 227,000 units last year, "
                "with the fourth quarter alone accounting for 76,000 units. "
                "Our goal for this year is 260,000 units. To help reach it, we will add a live chat service to our Web site in March. "
                "Please attend the planning meeting on January 15 at 10 A.M. in Room 5.\nAndrea",
            ),
        ),
        (
            q(
                "What is the purpose of the e-mail?",
                "To announce a new director",
                "To report results and plans",
                "To cancel a meeting",
                "To introduce a new product",
                "B",
                "Báo kết quả năm trước và kế hoạch năm nay.",
            ),
            q(
                "What will the company add in March?",
                "A new warehouse",
                "A live chat service",
                "A sales training course",
                "A mobile application",
                "B",
                "'add a live chat service to our Web site'.",
            ),
            q(
                "What is the sales target for this year?",
                "76,000 units",
                "227,000 units",
                "260,000 units",
                "300,000 units",
                "C",
                "'Our goal for this year is 260,000 units'.",
            ),
        ),
    ),
    Group(
        "SINGLE_PASSAGE",
        "product information",
        (
            Passage(
                "Product information",
                "AquaPure 300 Water Filter Pitcher\n"
                "The AquaPure 300 removes up to 95 percent of chlorine and other common impurities from tap water. "
                "It holds 2.5 liters and fits easily in most refrigerator doors. "
                "Each filter cartridge lasts for about 150 liters, or around two months for a typical family. "
                "Replacement cartridges are sold in packs of three. "
                "The pitcher is made from recyclable plastic and is dishwasher safe; the cartridge, however, must not be washed with soap.",
            ),
        ),
        (
            q(
                "How long does one cartridge usually last?",
                "Two weeks",
                "One month",
                "Two months",
                "Six months",
                "C",
                "'around two months for a typical family'.",
            ),
            q(
                "What is mentioned about the pitcher?",
                "It is made of glass.",
                "It can go in the dishwasher.",
                "It holds five liters.",
                "It is sold with three cartridges.",
                "B",
                "'dishwasher safe'.",
            ),
            q(
                "What should users NOT do?",
                "Store the pitcher in the refrigerator",
                "Recycle the pitcher",
                "Wash the cartridge with soap",
                "Use tap water",
                "C",
                "'the cartridge ... must not be washed with soap'.",
            ),
        ),
    ),
    Group(
        "SINGLE_PASSAGE",
        "online chat discussion",
        (
            Passage(
                "Online chat",
                "Nina Kraus [9:15]: The packaging supplier says the new boxes won't be ready until next Thursday.\n"
                "Omar Haddad [9:16]: We promised the first shipment to Belmont Stores by Wednesday.\n"
                "Nina Kraus [9:17]: Could we use the old boxes for this order only?\n"
                "Omar Haddad [9:19]: I think so. We still have about 800 in the warehouse.\n"
                "Lena Fox [9:21]: The old boxes don't show the new logo, though. Belmont might mind.\n"
                "Omar Haddad [9:22]: I'll call their buyer this morning and ask.",
            ),
        ),
        (
            q(
                "What is the problem?",
                "Some boxes will arrive late.",
                "A shipment was lost.",
                "A client canceled an order.",
                "The warehouse is full.",
                "A",
                "Hộp mới chưa sẵn sàng đến thứ Năm tới.",
            ),
            q(
                "What is suggested about the old boxes?",
                "They are too small.",
                "They do not have the current logo.",
                "They must be ordered again.",
                "They were damaged.",
                "B",
                "'The old boxes don't show the new logo'.",
            ),
            q(
                'At 9:21, what does Ms. Fox mean when she writes, "Belmont might mind"?',
                "The client may not like the old packaging.",
                "The client will pay more.",
                "The client wants a faster delivery.",
                "The client has changed its address.",
                "A",
                "Khách có thể không hài lòng với hộp cũ.",
            ),
        ),
    ),
    Group(
        "SINGLE_PASSAGE",
        "article",
        (
            Passage(
                "Article",
                "Cafe Chain Tests Reusable Cups\n"
                "BRIGHTON - Morning Brew, a chain of 45 cafes, has begun a three-month trial of reusable cups at ten of its locations. "
                "Customers pay a $2 deposit for a sturdy cup, which they can return to any participating cafe for a refund or a clean cup. "
                "The company hopes to cut the number of paper cups it uses by half. "
                "If the trial is successful, the program will be introduced at all locations next year. "
                "Some customers have welcomed the idea, while others say they find it inconvenient to carry the cups.",
            ),
        ),
        (
            q(
                "How many cafes are taking part in the trial?",
                "Two",
                "Ten",
                "Forty-five",
                "Fifty",
                "B",
                "'at ten of its locations'.",
            ),
            q(
                "What happens when customers return a cup?",
                "They receive a free drink.",
                "They get their deposit back or a clean cup.",
                "They must pay a cleaning fee.",
                "They receive a discount coupon.",
                "B",
                "'for a refund or a clean cup'.",
            ),
            q(
                "What is Morning Brew's goal?",
                "To open more cafes",
                "To reduce paper cup use",
                "To raise coffee prices",
                "To sell cups online",
                "B",
                "'cut the number of paper cups ... by half'.",
            ),
            q(
                "What is mentioned about customer reactions?",
                "All customers like the program.",
                "Opinions are mixed.",
                "Most customers did not notice.",
                "Customers want metal cups.",
                "B",
                "Một số hoan nghênh, một số thấy bất tiện.",
            ),
        ),
    ),
    Group(
        "SINGLE_PASSAGE",
        "invoice",
        (
            Passage(
                "Invoice",
                "Greenleaf Office Furniture - Invoice #8813\nBill to: Castillo Law Group\nOrder date: May 2   Delivery date: May 9\n"
                "Ergonomic chair (x4) - $180 each - $720\nStanding desk (x2) - $450 each - $900\nAssembly service - $120\n"
                "Subtotal: $1,740\nDiscount (returning customer, 5%): -$87\nTotal due: $1,653\n"
                "Payment is due within 30 days of delivery.",
            ),
        ),
        (
            q(
                "What is indicated about Castillo Law Group?",
                "It has ordered from Greenleaf before.",
                "It paid in advance.",
                "It ordered four desks.",
                "It will assemble the furniture itself.",
                "A",
                "Được giảm giá khách hàng cũ (returning customer).",
            ),
            q(
                "By when must the invoice be paid?",
                "By May 9",
                "By June 1",
                "By June 8",
                "By June 30",
                "C",
                "30 ngày sau ngày giao 9/5 → khoảng 8/6.",
            ),
            q(
                "How much was charged for the standing desks?",
                "$120",
                "$450",
                "$720",
                "$900",
                "D",
                "2 bàn × $450 = $900.",
            ),
        ),
    ),
    Group(
        "SINGLE_PASSAGE",
        "notice",
        (
            Passage(
                "Notice",
                "Product Recall\n"
                "Sunny Day Toys is voluntarily recalling its Model 12 toy train sets sold between February 1 and April 30. "
                "A small part of the engine may come loose and could be swallowed by young children. "
                "No injuries have been reported. Customers should stop using the product immediately and return it to the store where it was purchased for a full refund. "
                "A receipt is not required. Other Sunny Day products are not affected.",
            ),
        ),
        (
            q(
                "Why is the product being recalled?",
                "It breaks easily.",
                "A part may detach.",
                "Its batteries overheat.",
                "It is too expensive.",
                "B",
                "'A small part ... may come loose'.",
            ),
            q(
                "What are customers asked to do?",
                "Contact the manufacturer",
                "Return the product to the store",
                "Order a replacement part",
                "Send photos of the product",
                "B",
                "'return it to the store where it was purchased'.",
            ),
            q(
                "What is true about the refund?",
                "It requires a receipt.",
                "It is only partial.",
                "It does not require proof of purchase.",
                "It is given as store credit.",
                "C",
                "'A receipt is not required'.",
            ),
        ),
    ),
    Group(
        "SINGLE_PASSAGE",
        "e-mail",
        (
            Passage(
                "E-mail",
                "To: Accounts Payable, Wexford Manufacturing\nFrom: Julia Brandt, Brandt Packaging\nDate: August 20\nSubject: Overdue payment\n"
                "Dear Sir or Madam,\n[1] Our records show that invoice #5521 for $3,400, which was due on July 31, has not yet been paid. "
                "[2] If payment has already been sent, please disregard this message. "
                "Otherwise, we would appreciate payment by August 31. [3] "
                "Please note that a late fee of 2 percent may be added to balances more than 30 days overdue. [4]\n"
                "Kind regards,\nJulia Brandt",
            ),
        ),
        (
            q(
                "Why did Ms. Brandt write the e-mail?",
                "To request a missing payment",
                "To place an order",
                "To correct an invoice",
                "To announce a price change",
                "A",
                "Hóa đơn quá hạn chưa thanh toán.",
            ),
            q(
                "When was the payment originally due?",
                "July 20",
                "July 31",
                "August 20",
                "August 31",
                "B",
                "'which was due on July 31'.",
            ),
            q(
                "What may happen if the balance remains unpaid?",
                "The account will be closed.",
                "An extra charge may be added.",
                "Deliveries will stop.",
                "A lawyer will be contacted.",
                "B",
                "Phí trễ hạn 2%.",
            ),
            q(
                "In which of the positions marked [1], [2], [3] and [4] does the following sentence best belong? "
                '"A copy of the invoice is attached for your reference."',
                "[1]",
                "[2]",
                "[3]",
                "[4]",
                "B",
                "Ngay sau câu nhắc hóa đơn #5521 chưa thanh toán → đính kèm bản sao → [2].",
            ),
        ),
    ),
    Group(
        "DOUBLE_PASSAGE",
        "e-mail and price list",
        (
            Passage(
                "E-mail",
                "To: orders@printhaus.com\nFrom: Kofi Mensah, Sunrise Bakery\nDate: April 2\n"
                "Hello,\nWe are opening a second bakery on May 1 and would like to order 2,000 flyers and 500 business cards. "
                "We need them by April 20 so that we can start advertising. "
                "Could you also tell me whether you offer design services? We do not yet have a design for the flyers.\nKofi Mensah",
            ),
            Passage(
                "Price list",
                "PrintHaus - Price List\nFlyers (per 1,000): $90\nBusiness cards (per 500): $45\nPosters (each): $12\n"
                "Design service: $60 per item\nStandard delivery: 7 business days | Rush delivery (3 business days): +25%\n"
                "Orders over $250 receive free standard delivery.",
            ),
        ),
        (
            q(
                "Why is Mr. Mensah placing an order?",
                "His bakery is moving.",
                "He is opening a new location.",
                "He is planning a party.",
                "His old cards are out of date.",
                "B",
                "Mở tiệm bánh thứ hai.",
            ),
            q(
                "How much will the printing of the flyers and cards cost before any services?",
                "$135",
                "$180",
                "$225",
                "$250",
                "C",
                "2 × $90 + $45 = $225.",
            ),
            q(
                "What service will Mr. Mensah most likely need?",
                "Poster printing",
                "Design",
                "Rush delivery",
                "Delivery to two addresses",
                "B",
                "Chưa có thiết kế tờ rơi.",
            ),
            q(
                "If Mr. Mensah adds design for the flyers, what will be true about his order?",
                "It will qualify for free standard delivery.",
                "It will cost less than $250.",
                "It will need rush delivery.",
                "It will include posters.",
                "A",
                "$225 + $60 = $285 > $250 → miễn phí giao hàng tiêu chuẩn.",
            ),
            q(
                "By when does Mr. Mensah need the items?",
                "April 2",
                "April 20",
                "May 1",
                "May 20",
                "B",
                "'We need them by April 20'.",
            ),
        ),
    ),
    Group(
        "DOUBLE_PASSAGE",
        "article and e-mail",
        (
            Passage(
                "Article",
                "Kestrel Motors to Open Plant in Dalton\n"
                "Kestrel Motors announced on Monday that it will build a new electric-scooter factory in Dalton. "
                "Construction will begin in September, and the factory is expected to open in 18 months. "
                "The plant will employ about 350 workers. Kestrel chose Dalton because of its skilled workforce and its location near the main highway. "
                "The company will hold a job fair at the Dalton Community Center next spring.",
            ),
            Passage(
                "E-mail",
                "To: Kestrel Motors Human Resources\nFrom: Sofia Lindqvist\n"
                "Hello,\nI read about your new factory in Dalton in the local newspaper. "
                "I have worked as a quality control technician at an electronics manufacturer for six years and live only ten minutes from the site. "
                "Could you tell me the date of the job fair and whether applications can also be sent online?\nSofia Lindqvist",
            ),
        ),
        (
            q(
                "What will the new factory produce?",
                "Cars",
                "Electric scooters",
                "Bicycles",
                "Batteries",
                "B",
                "'electric-scooter factory'.",
            ),
            q(
                "Why did Kestrel Motors choose Dalton?",
                "Low land prices",
                "Government support",
                "Skilled workers and highway access",
                "Its large population",
                "C",
                "'skilled workforce and its location near the main highway'.",
            ),
            q(
                "How did Ms. Lindqvist learn about the factory?",
                "From a coworker",
                "From a newspaper article",
                "At a job fair",
                "On a company Web site",
                "B",
                "'in the local newspaper'.",
            ),
            q(
                "What is suggested about Ms. Lindqvist?",
                "She has experience in quality control.",
                "She works for Kestrel Motors.",
                "She plans to move to Dalton.",
                "She attended the job fair.",
                "A",
                "Kỹ thuật viên kiểm soát chất lượng 6 năm.",
            ),
            q(
                "Where will the event Ms. Lindqvist asks about take place?",
                "At the factory site",
                "At the Dalton Community Center",
                "At Kestrel's main office",
                "Online",
                "B",
                "Hội chợ việc làm tổ chức tại Dalton Community Center.",
            ),
        ),
    ),
    Group(
        "TRIPLE_PASSAGE",
        "web page, e-mail and order confirmation",
        (
            Passage(
                "Web page",
                "Crestline Outdoor Gear - Shipping and Returns\n"
                "Standard shipping (5-7 business days): $6.95, free on orders over $75.\n"
                "Express shipping (2 business days): $14.95.\n"
                "Items may be returned within 60 days in their original condition. Members of the Crestline Club receive free return shipping.",
            ),
            Passage(
                "E-mail",
                "To: support@crestline.com\nFrom: Marcus Bell\nDate: October 3\n"
                "Hello,\nI ordered a tent and a sleeping bag last week (order #C-7781), but the sleeping bag is too short for me. "
                "I would like to exchange it for the long version of the same model. "
                "Since I am a Crestline Club member, I assume I don't have to pay to send it back. Please confirm.\nMarcus Bell",
            ),
            Passage(
                "Order confirmation",
                "Order #C-7781 - Crestline Outdoor Gear\nCustomer: Marcus Bell (Crestline Club)\n"
                "Trail tent, 2-person - $129.00\nSleeping bag, regular - $68.00\nShipping (standard): $0.00\nTotal: $197.00\nOrder date: September 26",
            ),
        ),
        (
            q(
                "What is indicated about standard shipping?",
                "It takes two days.",
                "It is free for large orders.",
                "It costs $14.95.",
                "It is only for members.",
                "B",
                "Miễn phí cho đơn trên $75.",
            ),
            q(
                "Why did Mr. Bell write the e-mail?",
                "To cancel an order",
                "To exchange an item",
                "To complain about a late delivery",
                "To join a club",
                "B",
                "Muốn đổi túi ngủ bản dài.",
            ),
            q(
                "Why was Mr. Bell's shipping free?",
                "He used a coupon.",
                "His order was over $75.",
                "He picked up the items.",
                "He chose express shipping.",
                "B",
                "Tổng $197 > $75 → miễn phí.",
            ),
            q(
                "What is true about Mr. Bell's assumption?",
                "It is correct because he is a club member.",
                "It is incorrect because the item was used.",
                "It is incorrect because 60 days have passed.",
                "It is correct because the tent was damaged.",
                "A",
                "Thành viên Crestline Club được miễn phí gửi trả.",
            ),
            q(
                "How much did Mr. Bell pay for the item he wants to exchange?",
                "$68.00",
                "$129.00",
                "$197.00",
                "$6.95",
                "A",
                "Túi ngủ bản thường giá $68.",
            ),
        ),
    ),
    Group(
        "TRIPLE_PASSAGE",
        "memo, schedule and e-mail",
        (
            Passage(
                "Memo",
                "To: All Store Employees\nFrom: Human Resources\n"
                "Our company will introduce a new point-of-sale system in all stores next month. "
                "Every employee who works at a register must complete a two-hour training session before November 1. "
                "Sessions are held at the regional training center. Employees will be paid for the training time.",
            ),
            Passage(
                "Schedule",
                "Point-of-Sale Training - Regional Training Center\n"
                "Session A: Tuesday, October 14, 9:00-11:00 A.M.\n"
                "Session B: Thursday, October 16, 2:00-4:00 P.M.\n"
                "Session C: Saturday, October 25, 10:00 A.M.-12:00 P.M.\n"
                "Session D: Monday, November 3, 9:00-11:00 A.M.\nMaximum 15 participants per session.",
            ),
            Passage(
                "E-mail",
                "To: Human Resources\nFrom: Grace Obi, Cashier, Elm Street Store\n"
                "Hello,\nI would like to sign up for the point-of-sale training. "
                "I have classes on Tuesday and Thursday mornings and I work every afternoon from Monday to Friday, so a weekend session would be best for me. "
                "Please let me know if there is still space.\nGrace Obi",
            ),
        ),
        (
            q(
                "What is the memo mainly about?",
                "A new store opening",
                "Required training on a new system",
                "A change in pay dates",
                "A new training center",
                "B",
                "Đào tạo bắt buộc về hệ thống POS mới.",
            ),
            q(
                "Which session does NOT meet the deadline stated in the memo?",
                "Session A",
                "Session B",
                "Session C",
                "Session D",
                "D",
                "Session D vào 3/11, sau hạn 1/11.",
            ),
            q(
                "What is mentioned about the training?",
                "It is unpaid.",
                "It lasts two hours.",
                "It is held at each store.",
                "It is optional.",
                "B",
                "'a two-hour training session'.",
            ),
            q(
                "Which session will Ms. Obi most likely attend?",
                "Session A",
                "Session B",
                "Session C",
                "Session D",
                "C",
                "Muốn buổi cuối tuần → Session C (thứ Bảy).",
            ),
            q(
                "What does Ms. Obi ask about?",
                "Whether a session is full",
                "How to reach the training center",
                "How much she will be paid",
                "Whether she can train online",
                "A",
                "'let me know if there is still space'.",
            ),
        ),
    ),
    Group(
        "TRIPLE_PASSAGE",
        "advertisement, e-mail and review",
        (
            Passage(
                "Advertisement",
                "Bloom & Co. Flower Delivery\nSame-day delivery for orders placed before 1 P.M. "
                "Bouquets from $35. Free delivery within the city on orders over $50. "
                "Corporate customers can open an account and receive monthly invoices.",
            ),
            Passage(
                "E-mail",
                "To: orders@bloomandco.com\nFrom: Hiroshi Tanaka, Office Manager, Velta Consulting\n"
                "Hello,\nOur company would like to send flowers to our clients every month. "
                "We would like to open a corporate account so that we can pay once a month. "
                "Our first order will be five $60 bouquets to different addresses in the city.\nHiroshi Tanaka",
            ),
            Passage(
                "Review",
                "Posted by H. Tanaka - Velta Consulting\n"
                "We have used Bloom & Co. for three months now. The flowers always arrive fresh and on time, and our clients love them. "
                "The monthly invoice makes our accounting much easier. "
                "My only suggestion is that they add a few more options for smaller budgets.",
            ),
        ),
        (
            q(
                "What is offered to corporate customers?",
                "A discount on all orders",
                "Monthly billing",
                "Free vases",
                "Weekend delivery",
                "B",
                "'receive monthly invoices'.",
            ),
            q(
                "What will be true about Velta Consulting's first order?",
                "It will be delivered free of charge.",
                "It will be delivered the next day.",
                "It will include a vase.",
                "It will be paid in cash.",
                "A",
                "Mỗi bó $60 (> $50), giao trong thành phố → miễn phí giao hàng.",
            ),
            q(
                "How much will the first order cost in total?",
                "$60",
                "$175",
                "$250",
                "$300",
                "D",
                "5 bó × $60 = $300.",
            ),
            q(
                "How long has Velta Consulting used Bloom & Co.?",
                "One month",
                "Two months",
                "Three months",
                "One year",
                "C",
                "'for three months now'.",
            ),
            q(
                "What does Mr. Tanaka suggest Bloom & Co. do?",
                "Deliver faster",
                "Offer cheaper choices",
                "Accept credit cards",
                "Open a new shop",
                "B",
                "Thêm lựa chọn cho ngân sách nhỏ.",
            ),
        ),
    ),
)

EXAM = DemoExam(
    key="practice-3",
    title="[DEMO] TOEIC Reading Practice Test 3",
    part5=PART5,
    part6=PART6,
    part7=PART7,
)
