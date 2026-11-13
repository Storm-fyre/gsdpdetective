import json
import math
import glob
import sys

# --- MASTER ROSTER: 84 UNIQUE PLACES ---
# 34 pure States/UTs + 2 shared ("both": Delhi NCR & Chandigarh) + 28 Target Cities + 20 DNA Probe Cities
# -> States Mode = 36 | Cities Mode = 50 (30 Targets + 20 Probes) | Combined Mode = 84
MASTER_ROSTER = {
    # STATES & UNION TERRITORIES (34 pure + 2 "both" = 36)
    "MH": {"name": "Maharashtra", "type": "state", "playable": True, "gdp_b": 558.0, "aliases": ["MH"]},
    "TN": {"name": "Tamil Nadu", "type": "state", "playable": True, "gdp_b": 403.0, "aliases": ["TN", "Madras"]},
    "UP": {"name": "Uttar Pradesh", "type": "state", "playable": True, "gdp_b": 348.0, "aliases": ["UP"]},
    "KA": {"name": "Karnataka", "type": "state", "playable": True, "gdp_b": 347.0, "aliases": ["KA", "Mysore"]},
    "GJ": {"name": "Gujarat", "type": "state", "playable": True, "gdp_b": 337.0, "aliases": ["GJ"]},
    "WB": {"name": "West Bengal", "type": "state", "playable": True, "gdp_b": 230.0, "aliases": ["WB", "Bengal"]},
    "RJ": {"name": "Rajasthan", "type": "state", "playable": True, "gdp_b": 225.0, "aliases": ["RJ"]},
    "AP": {"name": "Andhra Pradesh", "type": "state", "playable": True, "gdp_b": 208.0, "aliases": ["AP", "Andhra"]},
    "TG": {"name": "Telangana", "type": "state", "playable": True, "gdp_b": 203.0, "aliases": ["TG", "TS"]},
    "MP": {"name": "Madhya Pradesh", "type": "state", "playable": True, "gdp_b": 192.0, "aliases": ["MP"]},
    "KL": {"name": "Kerala", "type": "state", "playable": True, "gdp_b": 161.0, "aliases": ["KL"]},
    "HR": {"name": "Haryana", "type": "state", "playable": True, "gdp_b": 152.0, "aliases": ["HR"]},

    "DL": {
        "name": "Delhi NCR",
        "type": "both",
        "playable": True,
        "gdp_b": 235.0,
        "aliases": ["Delhi", "NCT of Delhi", "New Delhi", "NCR", "Gurugram", "Gurgaon", "Noida", "Faridabad", "Ghaziabad"],
        "scope": "Delhi, Gurugram, Noida, Faridabad & Ghaziabad"
    },
    "BR": {"name": "Bihar", "type": "state", "playable": True, "gdp_b": 124.0, "aliases": ["BR"]},
    "OD": {"name": "Odisha", "type": "state", "playable": True, "gdp_b": 112.0, "aliases": ["Orissa", "OD"]},
    "PB": {"name": "Punjab", "type": "state", "playable": True, "gdp_b": 101.0, "aliases": ["PB"]},
    "AS": {"name": "Assam", "type": "state", "playable": True, "gdp_b": 84.0, "aliases": ["AS"]},
    "CG": {"name": "Chhattisgarh", "type": "state", "playable": True, "gdp_b": 72.0, "aliases": ["CG"]},
    "JH": {"name": "Jharkhand", "type": "state", "playable": True, "gdp_b": 63.0, "aliases": ["JH"]},
    "UK": {"name": "Uttarakhand", "type": "state", "playable": True, "gdp_b": 48.0, "aliases": ["Uttaranchal", "UK"]},
    "JK": {"name": "Jammu and Kashmir", "type": "state", "playable": True, "gdp_b": 33.0, "aliases": ["J&K", "JK", "Kashmir"]},
    "HP": {"name": "Himachal Pradesh", "type": "state", "playable": True, "gdp_b": 29.0, "aliases": ["HP", "Himachal"]},
    "GA": {"name": "Goa", "type": "state", "playable": True, "gdp_b": 14.0, "aliases": ["GA"]},
    "TR": {"name": "Tripura", "type": "state", "playable": True, "gdp_b": 11.0, "aliases": ["TR"]},

    "CH": {
        "name": "Chandigarh",
        "type": "both",
        "playable": True,
        "gdp_b": 14.6,
        "aliases": ["Chandigarh Tricity", "Mohali", "Panchkula", "Tricity", "CH UT"],
        "scope": "Chandigarh, Mohali (SAS Nagar) & Panchkula"
    },
    "ML": {"name": "Meghalaya", "type": "state", "playable": True, "gdp_b": 7.3, "aliases": ["ML"]},
    "SK": {"name": "Sikkim", "type": "state", "playable": True, "gdp_b": 6.7, "aliases": ["SK"]},
    "PY": {"name": "Puducherry", "type": "state", "playable": True, "gdp_b": 6.6, "aliases": ["Pondicherry", "PY"]},
    "MN": {"name": "Manipur", "type": "state", "playable": True, "gdp_b": 6.1, "aliases": ["MN"]},
    "NL": {"name": "Nagaland", "type": "state", "playable": True, "gdp_b": 5.6, "aliases": ["NL"]},
    "AR": {"name": "Arunachal Pradesh", "type": "state", "playable": True, "gdp_b": 5.3, "aliases": ["AR", "Arunachal"]},
    "MZ": {"name": "Mizoram", "type": "state", "playable": True, "gdp_b": 4.6, "aliases": ["MZ"]},
    "AN": {"name": "Andaman and Nicobar Islands", "type": "state", "playable": True, "gdp_b": 1.8, "aliases": ["Andaman", "Port Blair"]},
    "DD": {"name": "Dadra & Nagar Haveli and Daman & Diu", "type": "state", "playable": True, "gdp_b": 1.4, "aliases": ["Daman", "Silvassa", "DNHDD"]},
    "LA": {"name": "Ladakh", "type": "state", "playable": True, "gdp_b": 0.7, "aliases": ["Leh", "Kargil"]},
    "LD": {"name": "Lakshadweep", "type": "state", "playable": True, "gdp_b": 0.3, "aliases": ["Kavaratti"]},

    # 28 PURE TARGET CITIES (+ DL & CH above = 30 PLAYABLE TARGET CITIES)
    "C_MUM": {"name": "Mumbai (MMR)", "type": "city", "playable": True, "gdp_b": 210.0, "aliases": ["Bombay", "Mumbai", "Navi Mumbai", "Thane", "MMR"], "scope": "Mumbai, Thane, Navi Mumbai & Raigad"},
    "C_BLR": {"name": "Bengaluru", "type": "city", "playable": True, "gdp_b": 145.0, "aliases": ["Bangalore", "BLR"], "scope": "Bengaluru Urban & Rural"},
    "C_MAA": {"name": "Chennai", "type": "city", "playable": True, "gdp_b": 115.0, "aliases": ["Madras", "Sriperumbudur"], "scope": "Chennai, Thiruvallur, Kancheepuram & Chengalpattu"},
    "C_HYD": {"name": "Hyderabad", "type": "city", "playable": True, "gdp_b": 102.0, "aliases": ["Secunderabad", "Cyberabad", "HYD"], "scope": "Hyderabad, Rangareddy, Medchal & Sangareddy"},
    "C_CCU": {"name": "Kolkata", "type": "city", "playable": True, "gdp_b": 95.0, "aliases": ["Calcutta", "Howrah"], "scope": "Kolkata, Howrah, North & South 24 Parganas, Hooghly"},
    "C_AMD": {"name": "Ahmedabad", "type": "city", "playable": True, "gdp_b": 82.0, "aliases": ["Amdavad", "Gandhinagar", "GIFT City"], "scope": "Ahmedabad & Gandhinagar"},
    "C_PNQ": {"name": "Pune", "type": "city", "playable": True, "gdp_b": 68.0, "aliases": ["Pimpri-Chinchwad", "Hinjewadi"], "scope": "Pune & Pimpri-Chinchwad"},
    "C_STV": {"name": "Surat", "type": "city", "playable": True, "gdp_b": 55.0, "aliases": ["Diamond City"], "scope": "Surat Metropolitan Region"},
    "C_VTZ": {"name": "Visakhapatnam", "type": "city", "playable": True, "gdp_b": 28.5, "aliases": ["Vizag", "Waltair"], "scope": "Visakhapatnam & Anakapalli"},
    "C_CJB": {"name": "Coimbatore", "type": "city", "playable": True, "gdp_b": 27.0, "aliases": ["Kovai"], "scope": "Coimbatore District"},
    "C_BDQ": {"name": "Vadodara", "type": "city", "playable": True, "gdp_b": 26.0, "aliases": ["Baroda"], "scope": "Vadodara District"},
    "C_NAG": {"name": "Nagpur", "type": "city", "playable": True, "gdp_b": 25.0, "aliases": ["Orange City"], "scope": "Nagpur Metropolitan Region"},
    "C_JAI": {"name": "Jaipur", "type": "city", "playable": True, "gdp_b": 23.5, "aliases": ["Pink City"], "scope": "Jaipur District"},
    "C_COK": {"name": "Kochi", "type": "city", "playable": True, "gdp_b": 21.0, "aliases": ["Cochin", "Ernakulam"], "scope": "Ernakulam / Greater Kochi"},
    "C_IDR": {"name": "Indore", "type": "city", "playable": True, "gdp_b": 20.5, "aliases": ["Pithampur"], "scope": "Indore & Pithampur Industrial Belt"},
    "C_LKO": {"name": "Lucknow", "type": "city", "playable": True, "gdp_b": 19.8, "aliases": ["Awadh"], "scope": "Lucknow District"},
    "C_TCR": {"name": "Thrissur", "type": "city", "playable": True, "gdp_b": 19.2, "aliases": ["Trichur"], "scope": "Thrissur District"},
    "C_VGA": {"name": "Vijayawada–Guntur", "type": "city", "playable": True, "gdp_b": 18.5, "aliases": ["Amaravati", "Bezawada", "Guntur"], "scope": "AP Capital Region (NTR, Krishna & Guntur)"},
    "C_RJT": {"name": "Rajkot", "type": "city", "playable": True, "gdp_b": 17.8, "aliases": ["Saurashtra"], "scope": "Rajkot District"},
    "C_BBI": {"name": "Bhubaneswar–Cuttack", "type": "city", "playable": True, "gdp_b": 17.2, "aliases": ["Cuttack", "Bhubaneswar", "Khordha"], "scope": "Khordha & Cuttack Twin City Region"},
    "C_TUP": {"name": "Tiruppur", "type": "city", "playable": True, "gdp_b": 16.8, "aliases": ["Knitwear Capital"], "scope": "Tiruppur District"},
    "C_SXV": {"name": "Salem", "type": "city", "playable": True, "gdp_b": 16.2, "aliases": ["Steel City TN"], "scope": "Salem District"},
    "C_ISK": {"name": "Nashik", "type": "city", "playable": True, "gdp_b": 15.8, "aliases": ["Nasik", "Wine Capital"], "scope": "Nashik District"},
    "C_PAT": {"name": "Patna", "type": "city", "playable": True, "gdp_b": 15.4, "aliases": ["Pataliputra"], "scope": "Patna Metropolitan Region"},
    "C_LUH": {"name": "Ludhiana", "type": "city", "playable": True, "gdp_b": 15.0, "aliases": ["Manchester of Punjab"], "scope": "Ludhiana District"},
    "C_TRV": {"name": "Thiruvananthapuram", "type": "city", "playable": True, "gdp_b": 14.2, "aliases": ["Trivandrum", "Technopark"], "scope": "Thiruvananthapuram District"},
    "C_JGA": {"name": "Jamnagar", "type": "city", "playable": True, "gdp_b": 13.8, "aliases": ["Oil City", "Reliance Refinery"], "scope": "Jamnagar District"},
    "C_IXM": {"name": "Madurai", "type": "city", "playable": True, "gdp_b": 13.4, "aliases": ["Temple City"], "scope": "Madurai District"},

    # 20 DNA PROBE CITIES (GUESSABLE FOR PROFILING, NOT PICKED AS MYSTERY TARGETS)
    "C_KNU": {"name": "Kanpur", "type": "city", "playable": False, "gdp_b": 13.0, "aliases": ["Cawnpore"], "scope": "Kanpur Nagar"},
    "C_CCJ": {"name": "Kozhikode", "type": "city", "playable": False, "gdp_b": 12.8, "aliases": ["Calicut"], "scope": "Kozhikode District"},
    "C_BHO": {"name": "Bhopal", "type": "city", "playable": False, "gdp_b": 12.5, "aliases": ["City of Lakes", "Mandideep"], "scope": "Bhopal & Mandideep"},
    "C_AGR": {"name": "Agra", "type": "city", "playable": False, "gdp_b": 12.2, "aliases": ["Taj City"], "scope": "Agra District"},
    "C_VNS": {"name": "Varanasi", "type": "city", "playable": False, "gdp_b": 11.8, "aliases": ["Benaras", "Banaras", "Kashi"], "scope": "Varanasi District"},
    "C_IXW": {"name": "Jamshedpur", "type": "city", "playable": False, "gdp_b": 11.5, "aliases": ["Tatanagar", "Steel City"], "scope": "East Singhbhum & Adityapur"},
    "C_RPR": {"name": "Raipur–Bhilai", "type": "city", "playable": False, "gdp_b": 11.2, "aliases": ["Bhilai", "Durg", "Raipur"], "scope": "Raipur & Durg–Bhilai"},
    "C_GAU": {"name": "Guwahati", "type": "city", "playable": False, "gdp_b": 10.8, "aliases": ["Gauhati", "Dispur"], "scope": "Kamrup Metropolitan"},
    "C_MYQ": {"name": "Mysuru", "type": "city", "playable": False, "gdp_b": 10.5, "aliases": ["Mysore"], "scope": "Mysuru District"},
    "C_IXE": {"name": "Mangaluru", "type": "city", "playable": False, "gdp_b": 10.2, "aliases": ["Mangalore", "Udupi"], "scope": "Dakshina Kannada"},
    "C_IXR": {"name": "Ranchi", "type": "city", "playable": False, "gdp_b": 9.8, "aliases": ["HEC Ranchi"], "scope": "Ranchi District"},
    "C_ATQ": {"name": "Amritsar", "type": "city", "playable": False, "gdp_b": 9.5, "aliases": ["Golden Temple City"], "scope": "Amritsar District"},
    "C_JUC": {"name": "Jalandhar", "type": "city", "playable": False, "gdp_b": 9.2, "aliases": ["Sports City"], "scope": "Jalandhar District"},
    "C_KTU": {"name": "Kota", "type": "city", "playable": False, "gdp_b": 8.9, "aliases": ["Coaching Capital"], "scope": "Kota District"},
    "C_UDR": {"name": "Udaipur", "type": "city", "playable": False, "gdp_b": 8.6, "aliases": ["Mewar"], "scope": "Udaipur District"},
    "C_MRB": {"name": "Morbi", "type": "city", "playable": False, "gdp_b": 8.4, "aliases": ["Ceramic City"], "scope": "Morbi District"},
    "C_MBD": {"name": "Moradabad", "type": "city", "playable": False, "gdp_b": 8.1, "aliases": ["Brass City", "Peetal Nagri"], "scope": "Moradabad District"},
    "C_TIR": {"name": "Tirupati", "type": "city", "playable": False, "gdp_b": 7.8, "aliases": ["Sri City", "Chittoor"], "scope": "Tirupati & Sri City"},
    "C_BDI": {"name": "Baddi–Solan", "type": "city", "playable": False, "gdp_b": 7.5, "aliases": ["Baddi", "Solan", "Nalagarh"], "scope": "Solan / Baddi–Barotiwala–Nalagarh"},
    "C_SLV": {"name": "Shimla", "type": "city", "playable": False, "gdp_b": 6.2, "aliases": ["Simla"], "scope": "Shimla District"}
}

def main():
    with open("sections.json", "r", encoding="utf-8") as f:
        sections_dict = json.load(f)
    with open("items.json", "r", encoding="utf-8") as f:
        items_dict = json.load(f)

    batch_files = sorted(glob.glob("batch*.json"))
    if not batch_files:
        print("No batch*.json files found yet. Waiting for Batches 2-8!")
        return

    raw_entities = {}
    for bf in batch_files:
        with open(bf, "r", encoding="utf-8") as f:
            data = json.load(f)
            for k, v in data.items():
                # Allow batch5.json to upgrade DL and CH from batch3/batch4
                if k in raw_entities and k not in ("DL", "CH"):
                    print(f"[ERROR] Duplicate entity ID '{k}' in {bf}")
                    sys.exit(1)
                raw_entities[k] = v

    errors = []
    warnings = []
    compiled_data = {}

    # Check if any roster entity is missing
    missing_ids = [rid for rid in MASTER_ROSTER if rid not in raw_entities]
    if missing_ids:
        warnings.append(f"Missing {len(missing_ids)} roster entities so far: {', '.join(missing_ids)}")

    for eid, payload in raw_entities.items():
        if eid not in MASTER_ROSTER:
            errors.append(f"[{eid}] Unknown entity ID (not in MASTER_ROSTER).")
            continue

        roster_info = MASTER_ROSTER[eid]
        total_gdp_usd = int(round(roster_info["gdp_b"] * 1_000_000_000))
        sec_pcts = payload.get("s", {})
        prod_pcts = payload.get("p", {})

        # 1. Check section keys and 100.00% sum
        for sk in sec_pcts:
            if sk not in sections_dict:
                errors.append(f"[{eid}] Invalid section ID '{sk}'.")
        sec_sum = round(sum(sec_pcts.values()), 2)
        if abs(sec_sum - 100.00) > 0.01:
            errors.append(f"[{eid}] Section percentages sum to {sec_sum:.2f}%, expected 100.00%.")

        # 2. Check product keys, >= 0.50% rule, and group by section
        sec_prod_sums = {str(i): 0.0 for i in range(1, 13)}
        round_ending_count = 0

        for pid, pval in prod_pcts.items():
            if pid not in items_dict:
                errors.append(f"[{eid}] Unknown item ID '{pid}' (not in items.json).")
                continue
            if pval < 0.50:
                errors.append(f"[{eid}] Item '{pid}' ({items_dict[pid]}) is {pval}%, below 0.50% cutoff.")
            sec_id = str(int(pid) // 100)
            sec_prod_sums[sec_id] = round(sec_prod_sums[sec_id] + pval, 2)

            # Check for excessive .00 / .50 numbers
            frac = round((pval * 100) % 50)
            if frac == 0:
                round_ending_count += 1

        if len(prod_pcts) > 0 and (round_ending_count / len(prod_pcts)) > 0.35:
            warnings.append(f"[{eid}] {round_ending_count}/{len(prod_pcts)} items end in .00 or .50.")

        # 3. Check section total >= sum of leaves in that section
        for sid, lsum in sec_prod_sums.items():
            stotal = round(sec_pcts.get(sid, 0.0), 2)
            if lsum - stotal > 0.01:
                errors.append(
                    f"[{eid}] Section {sid} ({sections_dict[sid]}) leaves sum to {lsum:.2f}% > section total {stotal:.2f}%."
                )

        # 4. Build final dollar object for data.json
        sections_usd = {}
        for i in range(1, 13):
            sid = str(i)
            pct = sec_pcts.get(sid, 0.0)
            sections_usd[sid] = int(round(total_gdp_usd * (pct / 100.0)))

        top_products = []
        for pid, pval in sorted(prod_pcts.items(), key=lambda x: x[1], reverse=True):
            top_products.append({
                "id": pid,
                "v": int(round(total_gdp_usd * (pval / 100.0))),
                "s": round(pval, 2)
            })

        compiled_data[eid] = {
            "meta": {
                "id": eid,
                "name": roster_info["name"],
                "type": roster_info["type"],
                "playable": roster_info["playable"],
                "total_exports": total_gdp_usd,
                "product_count": len(top_products),
                "aliases": roster_info.get("aliases", []),
                "scope": roster_info.get("scope", "")
            },
            "sections": sections_usd,
            "top_products": top_products
        }

    # 5. Cosine Similarity Uniqueness Check
    eids = list(raw_entities.keys())
    for i in range(len(eids)):
        for j in range(i + 1, len(eids)):
            a, b = eids[i], eids[j]
            pa, pb = raw_entities[a]["p"], raw_entities[b]["p"]
            all_keys = set(pa.keys()) | set(pb.keys())
            dot = sum(pa.get(k, 0.0) * pb.get(k, 0.0) for k in all_keys)
            na = math.sqrt(sum(v * v for v in pa.values()))
            nb = math.sqrt(sum(v * v for v in pb.values()))
            sim = (dot / (na * nb)) * 100.0 if (na * nb) > 0 else 0.0
            if sim > 95.0:
                warnings.append(f"High Cosine similarity ({sim:.1f}%) between {a} and {b}.")

    if warnings:
        print(f"--- WARNINGS ({len(warnings)}) ---")
        for w in warnings:
            print("  [WARN]", w)

    if errors:
        print(f"\n--- VALIDATION FAILED ({len(errors)} ERRORS) ---")
        for e in errors:
            print("  [ERROR]", e)
        sys.exit(1)

    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(compiled_data, f, separators=(",", ":"))

    print(f"SUCCESS! Validated {len(compiled_data)}/{len(MASTER_ROSTER)} entities and built data.json.")

if __name__ == "__main__":
    main()