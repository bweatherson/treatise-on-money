"""Structure of Volume I, transcribed from the printed Contents (pp. ix-xiii).

Each chapter: (number, title, first page, [sections]).
Each section: (label, title, page). Labels are as printed: "(i.)", "a.", "1.", "I." ...
Sub-sections (Chapter 8) carry a level of 3; ordinary sections are level 2.
"""

VOLUME = 1
VOLUME_TITLE = "The Pure Theory of Money"

# seq (HathiTrust page-scan number) = printed page + SEQ_OFFSET for the arabic pages
SEQ_OFFSET = 24
LAST_PAGE = 363

FRONT = {
    "preface": {"title": "Preface", "seqs": list(range(11, 15)), "pages": ["v", "vi", "vii", "viii"]},
}

BOOKS = [
    ("I", "The Nature of Money", 1, [
        (1, "The Classification of Money", 3, [
            ("(i.)", "Money and Money-of-Account", 3),
            ("(ii.)", "Money-Proper and Bank-Money", 5),
            ("(iii.)", "Representative Money", 6),
            ("(iv.)", "The Forms of Money", 7),
            ("(v.)", "Current Money", 9),
            ("(vi.)", "Illustrations from History", 11),
            ("(vii.)", "The Evolution of Managed Money", 15),
        ]),
        (2, "Bank-Money", 23, [
            ("(i.)", 'The "Creation" of Bank-Money', 23),
            ("(ii.)", "Current Money is predominantly Bank-Money", 31),
        ]),
        (3, "The Analysis of Bank-Money", 34, [
            ("(i.)", "Income-deposits, Business-deposits and Savings-deposits", 34),
            ("(ii.)", "Demand-deposits and Time-deposits", 36),
            ("(iii.)", "Deposits and Overdrafts", 41),
            ("(iv.)", "The Volume of Deposits in relation to the Volume of Transactions", 43),
        ]),
    ]),
    ("II", "The Value of Money", 51, [
        (4, "The Purchasing Power of Money", 53, [
            ("(i.)", "The Meaning of Purchasing Power", 53),
            ("(ii.)", "The Consumption Standard", 57),
            ("(iii.)", "The Earnings Standard", 63),
            ("(iv.)", "Working-class Index Numbers", 64),
        ]),
        (5, "The Plurality of Secondary Price-Levels", 65, [
            ("(i.)", "The Wholesale Standard", 66),
            ("(ii.)", "International Standards", 69),
        ]),
        (6, "Currency Standards", 76, [
            ("(i.)", "The Cash-Transactions Standard and the Cash-Balances Standard", 76),
            ("(ii.)", 'Is there such a thing as an "Objective Mean Variation of General Prices"?', 79),
        ]),
        (7, "The Diffusion of Price-Levels", 89, []),
        (8, "The Theory of Comparisons of Purchasing Power", 95, [
            ("(i.)", "The Meaning of Comparisons of Purchasing Power", 95),
            ("(ii.)", "Methods of Approximation", 99),
            ("a.", "The Direct Method", 100, 3),
            ("b.", "The Indirect Method", 102, 3),
            ("1.", 'The "Highest Common Factor" Method', 105, 4),
            ("2.", "The Method of Limits", 109, 4),
            ("3.", 'The "Crossing of Formulae"', 111, 4),
            ("4.", "The Chain Method", 116, 4),
        ]),
    ]),
    ("III", "The Fundamental Equations of Money", 121, [
        (9, "Certain Definitions", 123, [
            ("(i.)", "Income, Profits, Savings and Investment", 123),
            ("(ii.)", "Available and Non-available Output", 127),
            ("(iii.)", "The Classification of Capital", 128),
            ("(iv.)", "Foreign Lending and the Foreign Balance", 131),
        ]),
        (10, "The Fundamental Equations for the Value of Money", 133, [
            ("(i.)", "The Fundamental Equations for the Value of Money", 135),
            ("(ii.)", "The Characteristics of Profit", 137),
            ("(iii.)", "The Price-level of New Investment-goods", 140),
            ("(iv.)", "The Relation of the Price-level to the Quantity of Money", 146),
        ]),
        (11, "The Conditions of Equilibrium", 151, [
            ("(i.)", "The Condition of Zero-profits", 151),
            ("(ii.)", "The Rate of Interest, or Bank-rate", 154),
            ("(iii.)", "Inflation and Deflation", 155),
            ("(iv.)", "The Causal Direction of Change", 156),
            ("(v.)", "The Behaviour of Entrepreneurs", 159),
            ("(vi.)", "The Condition of External Equilibrium", 161),
            ("(vii.)", "Changes in Price-Levels due to Spontaneous Changes in Earnings", 166),
        ]),
        (12, "The Distinction between Savings and Investment", 171, [
            ("(i.)", "Savings and Investment", 171),
            ("(ii.)", "An Illustration", 176),
            ("(iii.)", "Theories of Over-Saving", 178),
            ("(iv.)", "A Summary of the Argument", 179),
        ]),
        (13, 'The "Modus Operandi" of Bank-Rate', 185, [
            ("(i.)", "The Traditional Doctrine", 185),
            ("(ii.)", "The General Theory of Bank-rate", 200),
            ("(iii.)", "Some Special Aspects of Bank-rate", 209),
            ("(iv.)", "The Function of Bank-rate in Relation to External Equilibrium", 213),
            ("(v.)", "The Relation of Bank-rate to the Quantity of Money", 216),
        ]),
        (14, "Alternative Forms of the Fundamental Equation", 221, [
            ("(i.)", 'The "Real Balances" Quantity Equation', 222),
            ("(ii.)", 'The "Cambridge" Quantity Equation', 229),
            ("(iii.)", 'The "Fisher" Quantity Equation', 233),
            ("(iv.)", 'The Relationship between the "Cambridge" and the "Fisher" Equations', 237),
            ("(v.)", 'The Relationship between the "Fisher" Equation and the Fundamental Equations of Chapter 10', 239),
        ]),
    ]),
    ("IV", "The Dynamics of the Price-Level", 241, [
        (15, "The Industrial Circulation and the Financial Circulation", 243, [
            ("(i.)", "Industry and Finance distinguished and defined", 243),
            ("(ii.)", "Factors determining the Volume of the Industrial Circulation", 244),
            ("(iii.)", "Factors determining the Volume of the Financial Circulation", 248),
        ]),
        (16, "A Classification of the Causes of a Disequilibrium in the Purchasing Power of Money", 258, [
            ("I.", "Changes due to Monetary Factors", 259),
            ("II.", "Changes due to Investment Factors", 260),
            ("III.", "Changes due to Industrial Factors", 260),
        ]),
        (17, "Changes due to Monetary Factors", 262, [
            ("(i.)", "The Industrial Consequences of Changed Supply of Money", 262),
            ("(ii.)", "The Diffusion of a Change in the Total Deposits between the Different Kinds of Deposits", 265),
            ("(iii.)", "The Problems of the Transition", 269),
        ]),
        (18, "Changes due to Investment Factors", 276, [
            ("(i.)", "The Definition of the Credit Cycle", 277),
            ("(ii.)", "The Genesis and Life-history of a Credit Cycle", 279),
        ]),
        (19, "Some Special Aspects of the Credit Cycle", 293, [
            ("(i.)", 'The "Justification" of Commodity Inflation', 293),
            ("(ii.)", "The Incidence of Commodity Inflation", 298),
            ("(iii.)", "The Normal Course of a Credit Cycle", 302),
        ]),
        (20, "An Exercise in the Pure Theory of the Credit Cycle", 305, [
            ("(i.)", "The Standard Case", 306),
            ("(ii.)", "Eight Epilogues", 312),
            ("(iii.)", "The Generalised Case", 317),
        ]),
        (21, "Changes due to International Disequilibrium", 326, [
            ("(i.)", "Relative Price-levels and Relative Interest-rates as causes of Monetary Disequilibrium", 326),
            ("(ii.)", "The Relationships between Foreign Lending and Movements of Gold", 329),
            ("(iii.)", "The Net National Advantages of Foreign Investment", 343),
            ("(iv.)", "The Awkwardness of Changes due to International Factors", 346),
            ("(v.)", "The same Phenomena under Gold-Exchange Management", 350),
            ("(vi.)", "The same Phenomena in the Absence of an International Standard", 356),
        ]),
    ]),
]
