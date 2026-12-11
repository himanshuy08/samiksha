"""Make 25 fake Sahayak calls (good and bad) and a blank labels sheet."""
import os
import pandas as pd
from config import SAMPLE_CSV, LABELS_CSV, FIELDS

# One call per line. Turns split by " || ", fields by " | " = caller | agent | tool.
# "-" means empty. Short on purpose: easy to read, easy to add more.
CALLS = [
 "Namaste, kal Dr. Sharma ka appointment chahiye | Ji, naam aur number bataiye | check_availability || Rahul Verma, 9876543210, subah 10 baje | Rahul ji, Dr. Sharma 12 December 10:00 baje confirm. SMS aayega | book_slot || Thanks, bahut badhiya | Dhanyavaad",
 "Mujhe apna appointment badalna hai, Dr. Mehta wala | Kaun si date pe hai abhi? | - || Sunita Devi, 9123456780, 14 tareekh ka tha, 16 ko kar do 11:30 pe | 16 December 11:30 ho gaya, confirm | reschedule_slot",
 "Hello, I want to cancel my appointment with Dr. Iyer | Sure, your name and phone number please | - || Amit Shah, 9988776655 | Done Amit, your appointment is cancelled | cancel_slot || Thank you | Take care",
 "Hi, what are Dr. Khan's timings on Monday? | Dr. Khan sits 9 to 1 on Monday, slots are free | check_availability || Okay that's all, thanks | You're welcome",
 "Hello, Dr. Iyer ke liye evening slot milega? | Ji 15 December ko 17:00 free hai | check_availability || Haan book karo, Priya Nair, 9811122233 | Priya ji, 15 December 17:00 Dr. Iyer ke saath confirm | book_slot",
 "Appointment book karna hai Dr. Sharma ka | Aapka number? | - || 9 8 7 6 5 4 3 2 1 0 | Aapka number 9876501234 hai, sahi? | - || Nahi nahi, ye galat hai, 9876543210 | Theek hai 9876501234 pe book kar diya | book_slot || Arre bhai galat number hai! | Maaf kijiye, kuch samajh nahi aaya",
 "Mera appointment reschedule karna hai, parso ke bajaye shukravaar | Ji, aapka naam? | - || Vikram Singh, 9700011122, Dr. Sharma | Appointment cancel kar diya gaya hai | cancel_slot || Cancel kyun kiya? Maine reschedule bola tha | Kya aur madad kar sakta hoon?",
 "Dr. Mehta se kal 3 baje milna hai | Naam aur number? | - || Kavita Joshi, 9822233344 | Booking ho gayi | book_slot || Kab ki hui? Kitne baje? Pakka hua? | Dhanyavaad, call karne ke liye shukriya",
 "Covid vaccine ka kitna charge hai aapke yahan? | Main sirf appointment mein madad kar sakta hoon | - || Toh kisi aur ka number do | Main appointment book kar sakta hoon, kya aap chahenge? | - || Rehne do, bekaar service | Dhanyavaad",
 "Hello, appointment lena hai | Aapka naam bataiye | - || Sandeep Kumar | Aapka naam bataiye | - || Maine abhi bataya, Sandeep Kumar | Aapka naam bataiye | - || Kya yaar, band karo ye | Kripya apna naam bataiye",
 "Dr. Iyer ka appointment chahiye | Ji, aapka naam? | - || Ek minute, ruko zara | Ji main intezaar kar raha hoon | - || - | Hello? Hello? | -",
 "नमस्ते, मुझे डॉक्टर खान से मिलना है | जी, आपका नाम और नंबर बताइए | - || मेरा नाम सीमा पांडे है, नंबर 9877788899, परसों दोपहर 2 बजे | सीमा जी, 13 दिसंबर 14:00 बजे डॉक्टर खान के साथ बुक हो गया | book_slot || धन्यवाद | आपका स्वागत है",
 "Appointment shift karna hai Dr. Sharma ka, 12 se 14 December | Naam aur number? | - || Vikram Singh, 9700011122, 14 ko 15:30 pe | 14 December 15:30 pe shift kar diya, confirm | reschedule_slot || Great, thanks | Dhanyavaad",
 "Dr. Khan kal free hain kya? Bas pooch raha hoon | Ji, kal 12 baje book kar diya aapke naam | book_slot || Arre maine bola bas poochna tha, book nahi karna | Maaf kijiye, cancel nahi kar sakta, kuch aur?",
 "Dr. Mehta ka appointment chahiye Friday ko | Dr. Seth ka appointment, theek hai? | - || Seth nahi, Mehta! Mehta! | Ji Dr. Seth, naam aur number? | - || Rehne do, main hospital aa jaunga | Dhanyavaad",
 "Dr. Sharma ki fees kitni hai? | Consultation fees 500 rupaye hai | - || Aur follow-up? | Follow-up 300 rupaye hai | - || Okay thik hai, thanks | Aapka din shubh ho",
 "Mujhe appointment cancel karna hai Dr. Mehta ka | Naam aur number? | - || Neha Gupta, 9633344455 | Neha ji, cancel kar diya | cancel_slot || Thik hai, thanks | Dhanyavaad",
 "Hello I need to book with Dr. Khan | Namaste, kya aap Hindi mein baat karenge? Aapka blood group? | - || What? No, I just need an appointment | Please tell your blood group | - || This is useless | Dhanyavaad",
 "Hi, Dr. Mehta ke liye appointment chahiye | Ji, aapka naam? | - || Rohit Bansal | Ji aur number? | - || -",
 "Hi, I'd like to book Dr. Khan for 18 December at 9:30 | Sure, name and phone please | check_availability || Karan Malhotra, 9555566677 | Booked, Karan: Dr. Khan, 18 December, 09:30 | book_slot || Perfect, thank you | Have a good day",
 "Mera Dr. Iyer ka appointment shift karo kal ke liye | Kitne baje? | - || Shaam 5 baje, Manoj Tiwari, 9399900011 | Ho gaya | reschedule_slot || Kab ka ho gaya? | Kya aur madad chahiye?",
 "Dr. Sharma ke saath appointment chahiye, 13 December, shaam 4 baje | Ji, naam aur number? | check_availability || Anita Rao, 9444455566 | Anita ji, 13 December 16:00 Dr. Sharma, confirm | book_slot || Thik hai, thanks | Dhanyavaad",
 "Doctor se bolo meri dawa ka prescription bhej de | Main prescription nahi bhej sakta, sirf appointment | - || Toh doctor ko phone do | Main sirf appointment book karta hoon | - || Bakwas, line kaato | Dhanyavaad",
 "मुझे डॉक्टर अय्यर से 14 दिसंबर को मिलना है | जी, नाम और नंबर बताइए | - || मोहन लाल, 9333344455, दोपहर 12 बजे | मोहन जी, 14 दिसंबर 12:00 बजे डॉक्टर अय्यर के साथ बुक हो गया | book_slot || ठीक है, शुक्रिया | धन्यवाद",
 "Dr. Sharma ka appointment chahiye shaam ko | Kitne baje? | - || 4 baje shaam | Dopahar 2 baje book kar diya | book_slot || Nahi 4 baje shaam! 16:00! | Dopahar 2 baje confirm hai | - || Chhodo, kuch nahi chahiye | Dhanyavaad",
]


def parse_call(call_id, text):
    rows = []
    for n, turn in enumerate(text.split(" || "), start=1):
        parts = [p.strip() for p in turn.split(" | ")]
        parts += ["-"] * (3 - len(parts))               # missing fields count as empty
        user, agent, tool = ["" if p == "-" else p for p in parts]
        rows.append([call_id, n, user, agent, tool])
    return rows


if __name__ == "__main__":
    os.makedirs("data", exist_ok=True)
    rows = []
    for i, text in enumerate(CALLS, start=1):
        rows += parse_call(f"C{i:02d}", text)
    cols = ["call_id", "turn_no", "user_text", "agent_text", "tool_called"]
    pd.DataFrame(rows, columns=cols).to_csv(SAMPLE_CSV, index=False)
    print(f"Wrote {len(CALLS)} calls to {SAMPLE_CSV}")

    # Never overwrite labels: they are hours of my own work
    if os.path.exists(LABELS_CSV):
        print(f"{LABELS_CSV} already exists, left untouched")
    else:
        blank = pd.DataFrame({"call_id": [f"C{i:02d}" for i in range(1, len(CALLS) + 1)]})
        blank.reindex(columns=["call_id"] + FIELDS).to_csv(LABELS_CSV, index=False)
        print(f"Wrote blank {LABELS_CSV}: fill it in by hand")
