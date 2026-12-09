"""Keyword rules for headline types. Fixed before PREREG34 was run (three rules tightened after a check on made-up examples, before any data was read)."""
import re

F = re.IGNORECASE
TYPES = {
    "earnings": r"\b(earnings|eps|q[1-4]|(first|second|third|fourth)[- ]quarter|quarter (results|profit|loss)|results|profit (rises|falls|jumps|drops)|beats|misses|tops estimates)\b",
    "guidance": r"\b(guidance|outlook|forecast|raises (fy|full[- ]year|view)|cuts (fy|full[- ]year|view)|warns|profit warning|sees (fy|q[1-4]))\b",
    "analyst rating": r"\b(upgrades?|downgrades?|price target|initiates?|reiterates?|overweight|underweight|outperform|underperform|buy rating|sell rating)\b(?!.*\b(moody|fitch|s&p|credit)\b)",
    "deal": r"\b(acquires?|acquisition|agrees to buy|to buy .{0,40}(for \$|stake|unit|business)|merger|merge|takeover|buyout|bid for|offer for|divest|spin[- ]?off|sells? (unit|division|stake))\b",
    "legal or regulatory": r"\b(lawsuit|sues?|sued|settles?|settlement|probe|investigation|subpoena|fined?|penalty|recall|antitrust|indict|fraud)\b",
    "management change": r"\b(ceo|chief executive|chairman|president)\b.*\b(resigns?|steps? down|retires?|ousted|fired|named|appoints?|departs?|to leave)\b|\b(names|appoints) (new )?(ceo|chief executive)\b",
    "payout raised": r"\b((raises?|hikes?|boosts?|increases?|lifts?) (quarterly |its |the )*(dividend|payout)|dividend (increase|hike|raise)|special dividend|buyback|share repurchase|repurchase (program|plan|authori[sz]ation)|to repurchase)\b",
    "payout cut": r"\b((cuts?|slashes?|suspends?|eliminates?|halts?|scraps?|reduces?) (quarterly |its |the )*(dividend|payout|buyback)|dividend (cut|suspension))\b",
    "debt raised": r"\b((senior |unsecured |secured )?notes offering|prices? .{0,30}(notes|bonds?)|(notes|bond|debt) (offering|sale|issue)|term loan|credit facility|revolving credit|refinanc\w*|to sell .{0,20}(notes|bonds?)|raises? .{0,15}debt)\b",
    "shares issued": r"^(?!.*\b(notes|bonds?|debt)\b).*\b((public|secondary|follow[- ]on|stock|share|equity) offering|prices? .{0,25}shares|offering of .{0,20}(shares|stock)|to sell .{0,20}shares|sells? shares|raises? .{0,15}equity)\b|\bconvertible\b",
    "rating cut": r"\b((moody'?s?|fitch|s&p|standard & poor'?s?)\b.*\b(cuts?|downgrades?|lowers?|junk|negative)|(credit|debt) rating .{0,20}(cut|downgrad|lowered)|cut to junk|downgraded to junk)\b",
    "rating raised": r"\b((moody'?s?|fitch|s&p|standard & poor'?s?)\b.*\b(raises?|upgrades?|lifts?|positive)|(credit|debt) rating .{0,20}(rais|upgrad|lift))\b",
    "finance chief leaving": r"\b(cfo|chief financial officer|finance chief)\b.*\b(resigns?|steps? down|retires?|departs?|to leave|leaves|leaving|ousted|fired|exit)\b|\b(resignation|departure) of (its )?(cfo|chief financial officer)\b",
}
RX = {k: re.compile(v, F) for k, v in TYPES.items()}
SIGNED = {"payout cut": -1, "shares issued": -1, "rating cut": -1, "finance chief leaving": -1, "payout raised": +1, "rating raised": +1}
