#!/usr/bin/env python3
"""
Park Regency — Welcome Guide content

The guide's copy lives here as data so it can be edited without touching layout
code. `generate_welcome_guide.py` renders it.

Each entry is a page. `kind` selects the layout; the remaining keys are content.
"""

TITLE = "The Park Regency Difference"

GUIDE = [
    {
        "kind": "cover",
        "title": "Welcome Guide",
        "subtitle": TITLE,
        "footer": "www.parkregency.com",
    },
    {
        "kind": "feature",
        "nav": "About Park Regency",
        "eyebrow": "About Us",
        "title": "Meet the Team",
        "body": (
            "At Park Regency, we embody Mindset, Commitment, Execution, Marketing, "
            "and Mastery. We develop these traits within our agents through daily "
            "classes and workshops as well as our mentorship programs. Our agents "
            "blend these values around their own strengths, propelling them to reach "
            "new heights of success both in business and their personal lives. We have "
            "a proven track record of helping our agents build wealth beyond real estate "
            "and we believe in helping them build outstanding character."
        ),
        "quote": ("The success of our agents in business and their personal lives "
                  "is what we strive for."),
        "quote_by": "Joe Alexander",
        "callout_label": "Our Philosophy",
        "callout": ("Change and breakthroughs start with a positive mindset and the "
                    "commitment to never stop growing."),
        "list_label": "Our Core Values",
        "list": ["Mindset", "Commitment", "Execution", "Marketing", "Mastery"],
        "stat": ("50+", "Years of Excellence"),
    },
    {
        "kind": "feature",
        "nav": "Education & Mindset",
        "eyebrow": "Our Programs",
        "title": "In-Person Training",
        "body": (
            "At Park Regency, education goes beyond a computer screen. We have a "
            "philosophy that change and breakthroughs start with a positive mindset "
            "and ongoing education. We empower you to thrive in today's fast-changing "
            "market through in-person classes and workshops."
        ),
        "body2": (
            "These trainings include classes on developing a proper mindset, listing "
            "workshops, script training, marketing workshops, sales meetings, and "
            "1-on-1 field training where experienced mentors guide you through actual "
            "scenarios and situations."
        ),
        "list_label": "Programs",
        "list": ["Mindset Development", "Listing Workshops", "Script Training",
                 "Marketing Workshops", "Sales Meetings", "1-on-1 Field Training"],
        "stat": ("Daily", "Classes & Mentoring"),
    },
    {
        "kind": "stats",
        "nav": "In-House Marketing",
        "eyebrow": "What We Offer",
        "title": "In-House Marketing",
        "body": (
            "We have 2 full-time Marketing Directors to meet your demands with modern "
            "design and two high-speed printers. Requests for materials are typically "
            "ready within just a few hours. We're here to elevate your brand and make "
            "an impact in all of your marketing."
        ),
        "stats": [("2", "Full-Time Marketing Directors"),
                  ("2", "High-Speed In-House Printers"),
                  ("Same Day", "Most Requests Ready Within Hours"),
                  ("In-House", "Design, Print & Postage Services")],
        "list_label": "Our Services",
        "items": [
            ("Custom Designs", "Tailored to your brand — ready within hours"),
            ("Print Materials", "2 million+ pieces per year, all in-house"),
            ("Postage & Mail", "Fully coordinated, effortlessly delivered"),
        ],
        "stat": ("2M+", "Marketing Pieces Per Year"),
    },
    {
        "kind": "cards",
        "nav": "Agent Support Services",
        "eyebrow": "Support",
        "title": "Agent Support Services",
        "columns": 2,
        "items": [
            ("Administrative Staff",
             "Our administrative staff understands the daily challenges that realtors "
             "face and are committed to offer support in any way needed."),
            ("Transaction Coordinator",
             "Park Regency has many transaction coordinators available to help you "
             "focus on sales while they handle the complexities of every transaction."),
            ("Full Escrow Services",
             "Work with Mid-Valley Escrow and benefit from expertise gained through "
             "thousands of successful transactions. Dedicated to a stress-free process."),
            ("Lending Partners",
             "Park Regency has meticulously vetted and developed partnerships with "
             "diverse lenders who deeply understand the unique needs of individual buyers."),
        ],
    },
    {
        "kind": "people",
        "nav": "Mentorship",
        "eyebrow": "Mentorship",
        "title": "Learn From The Best",
        "people": [
            ("Joe Alexander",
             "Founder and President of Park Regency with over 50 years of real estate "
             "experience. Joe excels at simplifying complex challenges and guiding "
             "agents toward lasting success."),
            ("Ken Engeron",
             "Partner and VP of Marketing for over 35 years. Ken created the in-house "
             "marketing department and continues to lead it with unmatched talent and "
             "strategic vision."),
            ("Scott Green",
             "A veteran with over 40 years of experience and a career-long top producer. "
             "Scott regularly hosts training sessions and shares his wealth of knowledge "
             "with the team."),
            ("Jim Sandoval",
             "Top producing member since 2003. Jim attributes his success to Park "
             "Regency's coaching and is committed to sharing that expertise with agents "
             "at every level."),
            ("Patrick Pace",
             "Partner and CFO with over 35 years at Park Regency. Patrick's expertise in "
             "personal finance, debt reduction, and investing guides agents toward "
             "financial freedom."),
            ("Angel Garcia",
             "Consistent top producer who has invested deeply in coaching and industry "
             "learning. Angel generously shares his proven game plan to help agents "
             "elevate their businesses."),
        ],
    },
    {
        "kind": "feature",
        "nav": "Partnerships",
        "eyebrow": "Guest Appearances",
        "title": "Learning Beyond Boundaries",
        "body": (
            "At Park Regency, we believe that relationships are everything. Our "
            "commitment to building world-class partnerships brings the sharpest minds "
            "in business, motivation, and real estate directly to our agents — creating "
            "opportunities that simply don't exist at most brokerages."
        ),
        "body2": (
            "Through curated industry alliances with proven coaches and leaders, we "
            "equip our agents with perspectives that go far beyond real estate — from "
            "mastering the mindset of peak performers to learning the strategies of "
            "top-producing teams."
        ),
        "callout_label": "Our Commitment",
        "callout": (
            "We are dedicated to collaborating with industry professionals to offer you "
            "an unmatched learning experience. Our partnerships with top coaches and "
            "leaders bring real-world insights and practical strategies directly to our team."
        ),
    },
    {
        "kind": "cards",
        "nav": "Park Regency Advantages",
        "eyebrow": "Advantages",
        "title": "The Park Regency Advantage",
        "columns": 3,
        "items": [
            ("Design", "Our skilled designers craft visuals that captivate and "
                       "effectively convey your message — ready within hours."),
            ("Printing", "2 million+ pieces printed annually in-house. Cutting-edge "
                         "capabilities that bring your ideas to life."),
            ("Postage", "Your marketing materials reach their intended audience "
                        "seamlessly — coordinated and delivered effortlessly."),
            ("Ice Cream Trucks", "Two branded Park Regency ice cream trucks create "
                                 "engaging, memorable interactions in the neighborhoods "
                                 "you serve."),
            ("Shared Promotions", "From Amazon gift card giveaways to Thanksgiving "
                                  "turkey drives and adopting a local elementary school."),
            ("Buying Power", "Coordinated bulk orders on office supplies and more — "
                             "company-sized discounts passed directly to agents."),
        ],
    },
    {
        "kind": "feature",
        "nav": "Company Events",
        "eyebrow": "Events",
        "title": "Life Beyond The Office",
        "body": (
            "At Park Regency we strive to cultivate a family atmosphere and host many "
            "events outside of the workplace to develop it. From our annual Holiday "
            "celebration and houseboat trip to other cocktail parties and social events, "
            "we enjoy the fun and camaraderie that extends past the business."
        ),
        "list_label": "Annual Programs",
        "list": ["Annual Holiday Celebration", "Houseboat Trip", "Cocktail Parties",
                 "Social Events", "Community Drives"],
        "stat": ("50+", "Years of Culture"),
    },
    {
        "kind": "feature",
        "nav": "Investment Club",
        "eyebrow": "Building Wealth Together",
        "title": "Park Regency Investment Club",
        "body": (
            "Introducing the Park Regency Investment Club, founded in November of 2002 "
            "by Chief Financial Officer Patrick Pace. What began as a modest investment "
            "among the founding members has now blossomed into an impressive portfolio "
            "with more than $1.3 million in assets."
        ),
        "body2": (
            "Patrick Pace's vision was to empower agents to cultivate long-term "
            "financial well-being. The heart of the Investment Club lies in its "
            "collaborative decision-making to invest in stocks, bonds, and investment "
            "funds, generating substantial returns over time."
        ),
        "callout_label": "Join Us",
        "callout": (
            "The Investment Club isn't just about financial growth; it's a testament to "
            "the power of collaboration and the drive to secure a brighter financial "
            "future. Ask Patrick Pace to learn more."
        ),
        "stat": ("$1.3M+", "In Club Assets"),
    },
    {
        "kind": "quotes",
        "nav": "Agent Testimonials",
        "eyebrow": "In Their Words",
        "title": "Agent Testimonials",
        "quotes": [
            ("Angel Garcia",
             "Within 5 years of getting my license, I was doing over 100 deals a year. "
             "I can't imagine my business without Park Regency's guidance. They've "
             "shaped me, professionally and personally."),
            ("Carey Eckert",
             "Park Regency Realty was the only logical choice. Its reputation for a "
             "strong support system, collaborative spirit, mentorship programs, and "
             "coaching seminars is unsurpassed. It's where success comes to thrive."),
            ("Jim Sandoval",
             "Once on board with the support of management, I quickly elevated my "
             "business and became a top producer while building a portfolio of "
             "investment properties."),
            ("Hector Palacios",
             "With the in-house marketing department and a renewed direction, I have "
             "tripled my business since coming aboard. The investment club alone was a "
             "game changer."),
            ("Shirley Andriopoulos",
             "Management is always there for me and doesn't compete with the agents. "
             "Park Regency was the #1 listings sold office in the San Fernando Valley — "
             "I came aboard and never looked back."),
        ],
    },
    {
        "kind": "back",
        "title": TITLE,
        "footer": "www.parkregency.com",
    },
]
