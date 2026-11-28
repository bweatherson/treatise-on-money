"""Structure of Volume II, transcribed from the printed Contents
(v.1 pp. xiv–xvii and v.2 pp. v–viii, which agree).

Each chapter: (number, title, first page, [sections]).
Each section: (label, title, page[, level]). Level defaults to 2 (##).
Chapter and section headings in the text use the wording printed at the head of
the chapter/section where it differs; build.py reports such differences.
"""

import json
import os

VOLUME = 2
VOLUME_TITLE = "The Applied Theory of Money"

# The v.2 scan repeats many pages, so printed pages map to scans through
# source/v2-pagemap.json (made by scripts/pagemap.py), not a fixed offset.
SEQ_OFFSET = None
_here = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(os.path.dirname(_here), "source", "v2-pagemap.json")) as _f:
    PAGE_MAP = {int(k): v for k, v in json.load(_f).items()}
LAST_PAGE = 408          # last page of Chapter 38 (the end of the text); the Index is pp. 409–424
INDEX_PAGES = (409, 424)

FRONT = {}

BOOKS = [
    ("V", "Monetary Factors and their Fluctuations", 1, [
        (22, "The Applied Theory of Money", 3, []),
        (23, "The Proportion of Savings-Deposits to Cash-Deposits", 7, [
            ("1.", "England", 8),
            ("2.", "The United States", 14),
            ("3.", "Elsewhere", 18),
        ]),
        (24, "The Velocities of Circulation", 20, [
            ("(i.)", 'The Conception of "Velocity" as applied to Bank Money', 20),
            ("(ii.)", "The Velocities of the Income-deposits and of the Business-deposits distinguished", 22),
            ("(iii.)", "The Velocity of the Income-deposits", 25),
            ("(iv.)", "The Velocity of the Business-deposits", 30),
            ("1.", "Great Britain", 31, 3),
            ("2.", "The United States", 35, 3),
            ("(v.)", "The Variability of the Velocity of the Business-deposits", 39),
            ("(vi.)", "Factors determining True Velocities", 43),
        ]),
        (25, "The Ratio of Bank Money to Reserve Money", 49, [
            ("(i.)", "The Stability of Reserve-ratios", 53),
            ("1.", "England", 55, 3),
            ("2.", "The United States", 61, 3),
            ("3.", "Elsewhere", 64, 3),
            ("(ii.)", "The Interchangeability of Non-Reserve Bank Assets", 66),
            ("(iii.)", "How ought the Reserve-ratio to be fixed?", 68),
        ]),
        (26, "The Activity of Business", 79, [
            ("(i.)", "The Influence of Business Activity on the Velocity of the Business-deposits", 79),
            ("(ii.)", "The Relation between the Bank Clearings and the Volume of Trade", 82),
            ("(iii.)", "Statistical Summary", 88),
        ]),
    ]),
    ("VI", "The Rate of Investment and its Fluctuations", 93, [
        (27, "Fluctuations in the Rate of Investment—I. Fixed Capital", 95, [
            ("(i.)", "The Statistical Indications", 97),
            ("(ii.)", "Theories of the Credit Cycle based on Fluctuations in Fixed Capital Investment", 99),
        ]),
        (28, "Fluctuations in the Rate of Investment—II. Working Capital", 102, [
            ("(i.)", "The Statistical Indications", 103),
            ("(ii.)", "The Theory of Working Capital", 116),
            ("(iii.)", "Productive and Unproductive Consumption", 124),
            ("(iv.)", "The True Wages Fund", 127),
        ]),
        (29, "Fluctuations in the Rate of Investment—III. Liquid Capital", 130, [
            ("(i.)", "Mr. Hawtrey's Theory of Liquid Stocks", 131),
            ("(ii.)", "The Obstacles to an Accumulation of Liquid Capital", 133),
            ("(iii.)", 'The "Carrying" Costs', 135),
            ("(iv.)", 'The Equation relating Price Fluctuations to "Carrying" Costs', 140),
            ("(v.)", 'The Theory of the "Forward Market"', 142),
            ("(vi.)", "Conclusion", 145),
        ]),
        (30, "Historical Illustrations", 148, [
            ("(i.)", "Spanish Treasure", 152),
            ("(ii.)", "The Depression of the Eighteen Nineties", 164),
            ("(iii.)", "The War Boom, 1914–18", 170),
            ("(iv.)", "The Post-war Boom, 1919–20", 176),
            ("(v.)", "Great Britain's Return to the Gold Standard", 181),
            ("(vi.)", "British Home and Foreign Investment after the Return to Gold", 184),
            ("(vii.)", "The United States, 1925–30", 190),
            ("(viii.)", 'The "Gibson Paradox"', 198),
        ]),
    ]),
    ("VII", "The Management of Money", 209, [
        (31, "The Problem of the Management of Money", 211, [
            ("(i.)", "Control of Prices through the Rate of Investment", 211),
            ("(ii.)", "The Dual Functions of Bankers", 213),
        ]),
        (32, "Methods of National Management—I. The Control of the Member Banks", 225, [
            ("(i.)", "The British System", 227),
            ("(ii.)", "The Continental System", 233),
            ("(iii.)", "The United States Federal Reserve System", 234),
            ("(iv.)", "Will Member Banks borrow from the Central Bank at a Rate above the Market?", 243),
            ("(v.)", "Open-market Policy further analysed", 250),
            ("(vi.)", "The Method of Varying Member Bank Reserve-ratios", 260),
        ]),
        (33, "Methods of National Management—II. The Regulation of the Central Reserves", 262, [
            ("(i.)", "Existing Methods of Regulating Note Issues", 265),
            ("(ii.)", "The Right Principles of Regulation", 272),
        ]),
        (34, "Problems of International Management—I. The Relations of Central Banks to One Another", 279, []),
        (35, "Problems of International Management—II. The Gold Standard", 289, [
            ("(i.)", "Auri sacra Fames", 289),
            ("(ii.)", "The Case for the Gold Standard", 293),
        ]),
        (36, "Problems of International Management—III. The Problem of National Autonomy", 302, [
            ("(i.)", "The Dilemma of an International System", 302),
            ("(ii.)", "Methods of Regulating the Rate of Foreign Lending", 306),
            ("(iii.)", "The Significance of the Gold Points", 319),
            ("(iv.)", "Should Standards of Value be International?", 332),
        ]),
        (37, "Problems of National Management—III. The Control of the Rate of Investment", 339, [
            ("(i.)", "Can the Banking System Control the Price-level?", 339),
            ("(ii.)", "Short-term Rates of Interest and Long-term Rates", 352),
            ("(iii.)", "Can the Banking System control the Rate of Investment?", 362),
            ("(a)", "The Direct Influence of the Short-term Rate of Interest", 363, 3),
            ("(b)", "The Fringe of Unsatisfied Borrowers", 364, 3),
            ("(c)", "Issue Houses and Underwriters", 367, 3),
            ("(d)", "Open-market operations to the point of Saturation", 369, 3),
            ("(e)", "International Complications", 374, 3),
            ("(iv.)", "The Slump of 1930", 377),
        ]),
        (38, "Problems of Supernational Management", 388, [
            ("(i.)", "The Dual Problem of Supernational Management", 389),
            ("(ii.)", "Methods of Supernational Management", 395),
            ("(iii.)", "The Bank of International Settlements", 402),
            ("(iv.)", "Conclusion", 405),
        ]),
    ]),
]
