const RECIPES = {};
const COPY = {
  en: { ingredients: "Ingredients", quantity: "Quantity", method: "Method", ask: "Ask the cook", amountMissing: "amount not said", assumed: "assumed", ready: "Ready when", heat: "Heat", time: "Time" },
  hi: { ingredients: "सामग्री", quantity: "मात्रा", method: "विधि", ask: "रसोइये से पूछें", amountMissing: "मात्रा नहीं बताई", assumed: "माना गया", ready: "तैयार जब", heat: "आँच", time: "समय" },
  kn: { ingredients: "ಪದಾರ್ಥಗಳು", quantity: "ಪ್ರಮಾಣ", method: "ವಿಧಾನ", ask: "ಅಡುಗೆಯವರನ್ನು ಕೇಳಿ", amountMissing: "ಪ್ರಮಾಣ ಹೇಳಿಲ್ಲ", assumed: "ಊಹಿಸಲಾಗಿದೆ", ready: "ಸಿದ್ಧ ಯಾವಾಗ", heat: "ಉರಿ", time: "ಸಮಯ" },
};

const TEXT = {
  "baby-corn": {
    hi: {
      title: "कुरकुरा चिली बेबी कॉर्न",
      ingredients: ["बेबी कॉर्न", "उबालने का पानी", "उबालने का नमक", "उबले बेबी कॉर्न पर नमक", "काली मिर्च", "लाल मिर्च पाउडर", "कश्मीरी लाल मिर्च", "कॉर्नफ्लोर", "मैदा", "तलने का तेल", "ग्रेवी का तेल", "अदरक", "लहसुन", "शिमला मिर्च", "प्याज", "सिरका", "चिली सॉस", "सोया सॉस", "टमाटर सॉस", "ग्रेवी की काली मिर्च", "स्लरी का कॉर्नफ्लोर", "स्लरी का पानी", "ग्रेवी पतली करने का पानी", "धनिया", "हरा प्याज"],
      steps: ["बेबी कॉर्न को तिरछा काटें। लंबे स्लाइस भी काट सकते हैं।", "एक बर्तन में पानी उबालने रखें।", "पानी उबलने पर नमक और कटे बेबी कॉर्न डालें।", "बेबी कॉर्न को 2.5 से 3 मिनट उबालें। सिर्फ लगभग 80% पकाएँ, बाकी तलते समय पकेंगे।", "उबले बेबी कॉर्न छान लें।", "छने बेबी कॉर्न को बाउल में डालें।", "हल्की नमी रहते थोड़ा और नमक डालें। उबालने वाला नमक पानी के साथ निकल गया है।", "आधा छोटा चम्मच काली मिर्च और आधा छोटा चम्मच लाल मिर्च डालें।", "अच्छे से मिलाएँ।", "रंग के लिए कश्मीरी लाल मिर्च डालकर मिलाएँ।", "3 बड़े चम्मच कॉर्नफ्लोर और 2 बड़े चम्मच मैदा डालें।", "मिलाएँ ताकि हर टुकड़े पर परत आ जाए।", "परत पतली लगे तो थोड़ा और कॉर्नफ्लोर या मैदा डालें।", "परत में पानी न डालें।", "तलने के लिए कढ़ाई में तेल गरम करें।", "तेल गरम होने पर एक-एक कर बेबी कॉर्न डालें।", "जितने टुकड़े कढ़ाई में आएँ उतने, मीडियम आँच पर तलें।", "तेल में डालने के बाद 40 से 50 सेकंड बिल्कुल न छुएँ।", "उसके बाद चम्मच से चलाएँ। तुरंत चलाएँगे तो परत उतर जाएगी।", "बेबी कॉर्न सुनहरा होने तक तलें।", "तले बेबी कॉर्न निकालकर छान लें।", "ग्रेवी के लिए कढ़ाई में 1 बड़ा चम्मच तेल डालें।", "तेल गरम होने पर बारीक अदरक और लहसुन डालें।", "तेज़ आँच पर 30 से 40 सेकंड हल्का भूनें। भूरा न होने दें।", "आधा कप शिमला मिर्च और आधा कप प्याज डालें।", "तेज़ आँच पर 40 से 50 सेकंड चलाएँ। सब्ज़ियाँ कुरकुरी रहें।", "कटोरी में आधा छोटा चम्मच सिरका और 1 बड़ा चम्मच चिली सॉस लें।", "डेढ़ बड़ा चम्मच सोया सॉस और 2 बड़े चम्मच टमाटर सॉस डालें।", "आधा छोटा चम्मच काली मिर्च डालें।", "सॉस अच्छे से मिलाएँ। चाहें तो सीधे कढ़ाई में भी डाल सकते हैं।", "सारा सॉस कढ़ाई में डालें।", "सॉस को सब्ज़ियों के साथ मिलाएँ।", "1 बड़ा चम्मच कॉर्नफ्लोर को थोड़े पानी में घोलकर स्लरी बनाएँ।", "स्लरी डालकर मिलाएँ।", "ग्रेवी बहुत गाढ़ी लगे तो लगभग 1 बड़ा चम्मच पानी डालें।", "सारे तले बेबी कॉर्न ग्रेवी में डालें।", "तेज़ आँच पर चलाएँ जब तक सॉस चिपक न जाए।", "आँच बंद करें। ज्यादा पकाने से कुरकुरापन चला जाता है।", "थोड़ा धनिया डालें, या हरा प्याज अगर हो।"],
    },
    kn: {
      title: "ಕ್ರಿಸ್ಪಿ ಚಿಲ್ಲಿ ಬೇಬಿ ಕಾರ್ನ್",
      ingredients: ["ಬೇಬಿ ಕಾರ್ನ್", "ಕುದಿಸಲು ನೀರು", "ಕುದಿಸುವ ಉಪ್ಪು", "ಬೇಯಿಸಿದ ಬೇಬಿ ಕಾರ್ನ್ ಮೇಲೆ ಉಪ್ಪು", "ಕರಿಮೆಣಸು", "ಕೆಂಪು ಮೆಣಸಿನ ಪುಡಿ", "ಕಾಶ್ಮೀರಿ ಕೆಂಪು ಮೆಣಸಿನ ಪುಡಿ", "ಕಾರ್ನ್‌ಫ್ಲೋರ್", "ಮೈದಾ", "ಕರಿಯಲು ಎಣ್ಣೆ", "ಸಾಸ್‌ಗೆ ಎಣ್ಣೆ", "ಶುಂಠಿ", "ಬೆಳ್ಳುಳ್ಳಿ", "ಕ್ಯಾಪ್ಸಿಕಂ", "ಈರುಳ್ಳಿ", "ವಿನೆಗರ್", "ಚಿಲ್ಲಿ ಸಾಸ್", "ಸೋಯಾ ಸಾಸ್", "ಟೊಮ್ಯಾಟೊ ಸಾಸ್", "ಸಾಸ್‌ಗೆ ಕರಿಮೆಣಸು", "ಸ್ಲರಿಗೆ ಕಾರ್ನ್‌ಫ್ಲೋರ್", "ಸ್ಲರಿಗೆ ನೀರು", "ಸಾಸ್ ತೆಳು ಮಾಡಲು ನೀರು", "ಕೊತ್ತಂಬರಿ", "ಸ್ಪ್ರಿಂಗ್ ಈರುಳ್ಳಿ"],
      steps: ["ಬೇಬಿ ಕಾರ್ನ್ ಅನ್ನು ಓರೆಯಾಗಿ ಕತ್ತರಿಸಿ. ಉದ್ದನೆಯ ತುಂಡುಗಳನ್ನೂ ಮಾಡಬಹುದು.", "ಒಂದು ಪಾತ್ರೆಯಲ್ಲಿ ನೀರು ಕುದಿಸಲು ಇಡಿ.", "ನೀರು ಕುದಿಯುತ್ತಿದ್ದಾಗ ಉಪ್ಪು ಮತ್ತು ಕತ್ತರಿಸಿದ ಬೇಬಿ ಕಾರ್ನ್ ಹಾಕಿ.", "ಬೇಬಿ ಕಾರ್ನ್ ಅನ್ನು 2.5 ರಿಂದ 3 ನಿಮಿಷ ಕುದಿಸಿ. ಸುಮಾರು 80% ಮಾತ್ರ ಬೇಯಿಸಿ.", "ಬೇಯಿಸಿದ ಬೇಬಿ ಕಾರ್ನ್ ಬಸಿದುಕೊಳ್ಳಿ.", "ಬಸಿದ ಬೇಬಿ ಕಾರ್ನ್ ಅನ್ನು ಬಟ್ಟಲಿಗೆ ಹಾಕಿ.", "ಸ್ವಲ್ಪ ತೇವ ಇರುವಾಗ ಇನ್ನಷ್ಟು ಉಪ್ಪು ಹಾಕಿ.", "ಅರ್ಧ ಟೀ ಚಮಚ ಕರಿಮೆಣಸು ಮತ್ತು ಅರ್ಧ ಟೀ ಚಮಚ ಕೆಂಪು ಮೆಣಸಿನ ಪುಡಿ ಹಾಕಿ.", "ಚೆನ್ನಾಗಿ ಕಲಸಿ.", "ಬಣ್ಣಕ್ಕಾಗಿ ಕಾಶ್ಮೀರಿ ಕೆಂಪು ಮೆಣಸಿನ ಪುಡಿ ಹಾಕಿ ಕಲಸಿ.", "3 ಟೇಬಲ್ ಚಮಚ ಕಾರ್ನ್‌ಫ್ಲೋರ್ ಮತ್ತು 2 ಟೇಬಲ್ ಚಮಚ ಮೈದಾ ಹಾಕಿ.", "ಪ್ರತಿ ತುಂಡಿಗೂ ಲೇಪ ಬರುವಂತೆ ಕಲಸಿ.", "ಲೇಪ ತೆಳುವಾಗಿದ್ದರೆ ಇನ್ನಷ್ಟು ಕಾರ್ನ್‌ಫ್ಲೋರ್ ಅಥವಾ ಮೈದಾ ಹಾಕಿ.", "ಲೇಪಕ್ಕೆ ನೀರು ಹಾಕಬೇಡಿ.", "ಕರಿಯಲು ಕಡಾಯಿಯಲ್ಲಿ ಎಣ್ಣೆ ಬಿಸಿ ಮಾಡಿ.", "ಎಣ್ಣೆ ಬಿಸಿಯಾದ ಮೇಲೆ ಒಂದೊಂದಾಗಿ ಬೇಬಿ ಕಾರ್ನ್ ಹಾಕಿ.", "ಕಡಾಯಿಯಲ್ಲಿ ಹಿಡಿಯುವಷ್ಟು ಮಾತ್ರ, ಮಧ್ಯಮ ಉರಿಯಲ್ಲಿ ಕರಿಯಿರಿ.", "ಎಣ್ಣೆಗೆ ಹಾಕಿದ ನಂತರ 40 ರಿಂದ 50 ಸೆಕೆಂಡು ಮುಟ್ಟಬೇಡಿ.", "ನಂತರ ಚಮಚದಿಂದ ತಿರುಗಿಸಿ. ತಕ್ಷಣ ತಿರುಗಿಸಿದರೆ ಲೇಪ ಬಿಟ್ಟುಹೋಗುತ್ತದೆ.", "ಬೇಬಿ ಕಾರ್ನ್ ಚಿನ್ನದ ಬಣ್ಣ ಬರುವವರೆಗೆ ಕರಿಯಿರಿ.", "ಕರಿದ ಬೇಬಿ ಕಾರ್ನ್ ತೆಗೆದು ಬಸಿದುಕೊಳ್ಳಿ.", "ಸಾಸ್‌ಗೆ ಕಡಾಯಿಯಲ್ಲಿ 1 ಟೇಬಲ್ ಚಮಚ ಎಣ್ಣೆ ಹಾಕಿ.", "ಎಣ್ಣೆ ಬಿಸಿಯಾದ ಮೇಲೆ ಸಣ್ಣಗೆ ಕತ್ತರಿಸಿದ ಶುಂಠಿ ಮತ್ತು ಬೆಳ್ಳುಳ್ಳಿ ಹಾಕಿ.", "ಹೆಚ್ಚು ಉರಿಯಲ್ಲಿ 30 ರಿಂದ 40 ಸೆಕೆಂಡು ಹುರಿಯಿರಿ. ಕಂದು ಆಗದಂತೆ ನೋಡಿ.", "ಅರ್ಧ ಕಪ್ ಕ್ಯಾಪ್ಸಿಕಂ ಮತ್ತು ಅರ್ಧ ಕಪ್ ಈರುಳ್ಳಿ ಹಾಕಿ.", "ಹೆಚ್ಚು ಉರಿಯಲ್ಲಿ 40 ರಿಂದ 50 ಸೆಕೆಂಡು ಹುರಿಯಿರಿ. ತರಕಾರಿ ಗರಿಗರಿಯಾಗಿರಲಿ.", "ಬಟ್ಟಲಿನಲ್ಲಿ ಅರ್ಧ ಟೀ ಚಮಚ ವಿನೆಗರ್ ಮತ್ತು 1 ಟೇಬಲ್ ಚಮಚ ಚಿಲ್ಲಿ ಸಾಸ್ ಹಾಕಿ.", "ಒಂದೂವರೆ ಟೇಬಲ್ ಚಮಚ ಸೋಯಾ ಸಾಸ್ ಮತ್ತು 2 ಟೇಬಲ್ ಚಮಚ ಟೊಮ್ಯಾಟೊ ಸಾಸ್ ಹಾಕಿ.", "ಅರ್ಧ ಟೀ ಚಮಚ ಕರಿಮೆಣಸು ಹಾಕಿ.", "ಸಾಸ್ ಚೆನ್ನಾಗಿ ಕಲಸಿ.", "ಎಲ್ಲಾ ಸಾಸ್ ಅನ್ನು ಕಡಾಯಿಗೆ ಸುರಿಯಿರಿ.", "ಸಾಸ್ ಅನ್ನು ತರಕಾರಿಯೊಂದಿಗೆ ಕಲಸಿ.", "1 ಟೇಬಲ್ ಚಮಚ ಕಾರ್ನ್‌ಫ್ಲೋರ್ ಅನ್ನು ಸ್ವಲ್ಪ ನೀರಿನಲ್ಲಿ ಕಲಸಿ ಸ್ಲರಿ ಮಾಡಿ.", "ಸ್ಲರಿ ಹಾಕಿ ಕಲಸಿ.", "ಸಾಸ್ ತುಂಬಾ ಗಟ್ಟಿಯಾಗಿದ್ದರೆ ಸುಮಾರು 1 ಟೇಬಲ್ ಚಮಚ ನೀರು ಹಾಕಿ.", "ಕರಿದ ಬೇಬಿ ಕಾರ್ನ್ ಎಲ್ಲವನ್ನೂ ಸಾಸ್‌ಗೆ ಹಾಕಿ.", "ಸಾಸ್ ಅಂಟಿಕೊಳ್ಳುವವರೆಗೆ ಹೆಚ್ಚು ಉರಿಯಲ್ಲಿ ಕಲಸಿ.", "ಉರಿ ಆರಿಸಿ. ಹೆಚ್ಚು ಬೇಯಿಸಿದರೆ ಗರಿಗರಿ ಹೋಗುತ್ತದೆ.", "ಸ್ವಲ್ಪ ಕೊತ್ತಂಬರಿ ಹಾಕಿ, ಇದ್ದರೆ ಸ್ಪ್ರಿಂಗ್ ಈರುಳ್ಳಿ."],
    },
  },
  halwa: {
    hi: {
      title: "ड्रैगन फ्रूट हलवा",
      ingredients: ["ड्रैगन फ्रूट पल्प", "घी", "सूखा नारियल", "चीनी", "नमक", "टूटे काजू", "बटर पेपर"],
      steps: ["ड्रैगन फ्रूट काटकर पल्प बना लें।", "पल्प और घी को बड़े पैन में पकाएँ।", "उबलते पल्प में सूखा नारियल डालें।", "चीनी डालने से पहले मीडियम आँच पर चलाते रहें, जब तक नमी सूख न जाए।", "चीनी डालकर मिलाएँ।", "थोड़ा नमक डालें। रसोइया कहती हैं इससे स्वाद खुलता है।", "चीनी चाशनी जैसी हो जाए तो टूटे काजू डालकर मिलाएँ।", "हलवा बन जाए तो आँच से उतारकर बटर पेपर वाली ट्रे में फैलाएँ।", "हलवे को पूरी तरह ठंडा होने दें।", "जमे हलवे को टुकड़ों में काटें। जितना ठंडा रहे, स्वाद उतना अच्छा।"],
      words: ["ड्रैगन फ्रूट एल्ला कड़ेदु पल्प माडि आयितु", "इदन्नीग तुप्पदल्लिये बेयलिक्के हाकुवुदु", "डेसिकेटेड कोकोनट इदक्के हाकुवुदु", "सरियागि पसे हारबेकु सक्करे हाकुव मुंचे", "अदक्के ईग सक्करे हाकुत्ता इद्देने", "रुचिगे तक्क उप्पु स्वल्प", "मुरिदित्तंथ गेरु बीजवन्नु हाकिकोल्लु", "बटर पेपर हाकिकोल्लुवुदु", "हलवेल्ल ईग सरियागि तणिदिदे", "हलवेल्ल तुंडु माडि आयितु"],
    },
    kn: {
      title: "ಡ್ರ್ಯಾಗನ್ ಫ್ರೂಟ್ ಹಲ್ವಾ",
      ingredients: ["ಡ್ರ್ಯಾಗನ್ ಫ್ರೂಟ್ ಪಲ್ಪ್", "ತುಪ್ಪ", "ಒಣ ಕೊಬ್ಬರಿ", "ಸಕ್ಕರೆ", "ಉಪ್ಪು", "ಮುರಿದ ಗೋಡಂಬಿ", "ಬಟರ್ ಪೇಪರ್"],
      steps: ["ಡ್ರ್ಯಾಗನ್ ಫ್ರೂಟ್ ಕತ್ತರಿಸಿ ಪಲ್ಪ್ ಮಾಡಿ.", "ಪಲ್ಪ್ ಮತ್ತು ತುಪ್ಪವನ್ನು ದೊಡ್ಡ ಬಾಣಲೆಯಲ್ಲಿ ಬೇಯಿಸಿ.", "ಕುದಿಯುವ ಪಲ್ಪ್‌ಗೆ ಒಣ ಕೊಬ್ಬರಿ ಹಾಕಿ.", "ಸಕ್ಕರೆ ಹಾಕುವ ಮೊದಲು ತೇವ ಹೋಗುವವರೆಗೆ ಮಧ್ಯಮ ಉರಿಯಲ್ಲಿ ಕಲಸುತ್ತಾ ಬೇಯಿಸಿ.", "ಸಕ್ಕರೆ ಹಾಕಿ ಕಲಸಿ.", "ಸ್ವಲ್ಪ ಉಪ್ಪು ಹಾಕಿ. ಅಡುಗೆಯವರು ಇದು ರುಚಿ ತರುತ್ತದೆ ಎನ್ನುತ್ತಾರೆ.", "ಸಕ್ಕರೆ ಪಾಕವಾದ ಮೇಲೆ ಮುರಿದ ಗೋಡಂಬಿ ಹಾಕಿ ಕಲಸಿ.", "ಹಲ್ವಾ ಆದ ಮೇಲೆ ಉರಿ ಆರಿಸಿ ಬಟರ್ ಪೇಪರ್ ಹಾಕಿದ ತಟ್ಟೆಯಲ್ಲಿ ಹರಡಿ.", "ಹಲ್ವಾ ಸಂಪೂರ್ಣ ತಣ್ಣಗಾಗುವವರೆಗೆ ಬಿಡಿ.", "ಗಟ್ಟಿಯಾದ ಹಲ್ವಾವನ್ನು ತುಂಡು ಮಾಡಿ. ತಣ್ಣಗಾದಷ್ಟೂ ರುಚಿ ಹೆಚ್ಚು."],
      words: ["ಡ್ರ್ಯಾಗನ್ ಫ್ರೂಟ್ ಎಲ್ಲ ಕಡೆದು ಪಲ್ಪ್ ಮಾಡಿ ಆಯಿತು ನೋಡಿ ಎರಡು ಪಾತ್ರದಲ್ಲಿ ಪಲ್ಪ್ ರೆಡಿ ಆಗಿದೆ", "ಇದನ್ನೀಗ ತುಪ್ಪದಲ್ಲಿಯೇ ಬೇಯಲಿಕ್ಕೆ ಹಾಕುವುದು", "ಈಗ ನಾವು ಏನು ಮಾಡುತ್ತೇವೆ ಅಂತ ಹೇಳಿ ಡೆಸಿಕೇಟೆಡ್ ಕೋಕೋನಟ್ ಇದಕ್ಕೆ ಹಾಕುವುದು", "ಸರಿಯಾಗಿ ಪಸೆ ಹಾರಬೇಕು ಸಕ್ಕರೆ ಹಾಕುವ ಮುಂಚೆ ತೆಂಗಿನ ತುರಿಯನ್ನು ಹಾಕಿದ ಮೇಲೆ ಬೆಂಕಿ ಸಾಧಾರಣ ಮೀಡಿಯಂ ಫ್ಲೇಮ್ ಅಲ್ಲಿ ಇರಬೇಕು", "ಅದಕ್ಕೆ ಈಗ ಸಕ್ಕರೆ ಹಾಕುತ್ತಾ ಇದ್ದೇನೆ ಒಂದು ಐದು ಕೆಜಿ ಅಷ್ಟು ಉಂಟು", "ರುಚಿಗೆ ತಕ್ಕ ಉಪ್ಪು ಸ್ವಲ್ಪ", "ಈಗ ಪಾಕ ಆಗುತ್ತಾ ಉಂಟು ಮುರಿದಿಟ್ಟಂಥ ಗೇರು ಬೀಜವನ್ನು ಹಾಕಿಕೊಳ್ಳು", "ಪಾಕೆಲ್ಲ ಆದಮೇಲೆ ಈಗ ತೆಗೆದು ಇಟ್ಟರೆ ಹೇಗೆ ಹಾಕಿಕೊಳ್ಳುವುದು ಬಟರ್ ಪೇಪರ್ ಹಾಕಿಕೊಳ್ಳುವುದು", "ಹಲ್ವಾ ಎಲ್ಲ ಈಗ ಸರಿಯಾಗಿ ತಣಿದಿದೆ", "ಹಲ್ವಾ ಎಲ್ಲ ತುಂಡು ಮಾಡಿ ಆಯಿತು. ಒಳ್ಳೆ ಕಲರ್ ಬಂದಿದೆ"],
    },
  },
};

const FORMATS = ["mp3", "m4a", "wav", "mp4", "webm"];
let MAX_MINUTES = 8; // the live site's limit until the server's /limit says otherwise
let requestsLeft = null; // today's AWS requests left for everyone, from /limit; null when unknown or unlimited
const MAX_BYTES = 200 * 1024 * 1024;
const DEMOS = {
  1: {
    jobId: "20261219-205348-cea4b1",
    title: "Bisi Bele Bath",
    language: "Kannada",
    creator: "Bhat 'n' Bhat",
    youtube: "https://www.youtube.com/watch?v=jD_pWKP6EhU",
    license: "Creative Commons Attribution",
  },
  2: {
    jobId: "20261219-201631-0ca7d6",
    title: "Gajar ka Halwa",
    language: "Hindi",
    creator: "Kitchen ke kisse by Diksha",
    youtube: "https://www.youtube.com/watch?v=1yFn_cyDDr0",
    license: "Creative Commons Attribution",
  },
  3: {
    jobId: "20261219-152029-d18d5c",
    title: "Egg pasta",
    language: "English",
    creator: "Shiuly Gaikwad India",
    youtube: "https://www.youtube.com/watch?v=Pe09rx3rih4",
    license: "Creative Commons Attribution",
  },
};
let demoWaitToken = 0;
const STAGES = [
  { id: "uploading", label: "Uploading the recording" },
  { id: "transcribing", label: "Writing down what the cook says" },
  { id: "writing", label: "Turning it into steps" },
  { id: "clipping", label: "Cutting a voice clip for each step" },
  { id: "looking", label: "Looking at the cooking video" },
];

const state = { recipeId: "baby-corn", lang: "en", view: "paper", tab: "recipe", editing: false };
const voice = new Audio();
const spokenVoice = new Audio();
let spokenUrl = null;
let file = null;

function $(id) { return document.getElementById(id); }

function esc(text) {
  return String(text ?? "").replace(/[&<>"']/g, (ch) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
  }[ch]));
}

function dishIcon(id) {
  if (id === "halwa") return "i-halwa";
  if (id === "baby-corn") return "i-corn";
  return "i-dish";
}

const LANGUAGE_NAMES = {
  "hi-IN": "Hindi", "en-IN": "English", "ta-IN": "Tamil", "te-IN": "Telugu", "kn-IN": "Kannada",
  "ml-IN": "Malayalam", "mr-IN": "Marathi", "bn-IN": "Bengali", "gu-IN": "Gujarati",
  "pa-IN": "Punjabi", "or-IN": "Odia", "ne-NP": "Nepali",
};

function spokenName(recipe) {
  const names = Object.entries(recipe.language_mix || {})
    .sort((a, b) => b[1] - a[1])
    .map(([code]) => LANGUAGE_NAMES[code] || code);
  return names.join(" and ") || "the cook's language";
}

function chosenLanguages() {
  const code = $("spoken").value || "hi-IN";
  if (code !== "en-IN" && $("english-mix").checked && !$("english-mix").disabled) return ["en-IN", code];
  return [code];
}

let mixWasAvailable = true;

function syncLanguageChoice() {
  const option = $("spoken").selectedOptions[0];
  const mixed = option?.dataset.mixed === "true";
  const english = $("spoken").value === "en-IN";
  $("english-mix-row").hidden = english;
  $("english-mix").disabled = !mixed;
  if (!mixed) $("english-mix").checked = false;
  else if (!mixWasAvailable) $("english-mix").checked = true;
  mixWasAvailable = mixed;
  $("language-note").textContent = english
    ? "English is transcribed on its own."
    : mixed
      ? "Leave this on if the cook also speaks English."
      : "This language is transcribed on its own. English mixed in may be missed.";
}

async function loadLanguages() {
  const fallback = [
    { code: "hi-IN", name: "Hindi", native: "हिन्दी", mixed_english: true },
    { code: "en-IN", name: "English", native: "English", mixed_english: false },
    { code: "kn-IN", name: "Kannada", native: "ಕನ್ನಡ", mixed_english: false },
  ];
  let languages = fallback;
  try {
    const response = await fetch("languages");
    if (response.ok) languages = (await response.json()).languages || fallback;
  } catch {}
  $("spoken").innerHTML = languages.map((language) =>
    `<option value="${esc(language.code)}" data-mixed="${language.mixed_english ? "true" : "false"}">${esc(language.name)} · ${esc(language.native)}</option>`
  ).join("");
  $("spoken").value = "hi-IN";
  syncLanguageChoice();
}

function localized(recipeId, recipe) {
  const pack = TEXT[recipeId]?.[state.lang];
  return {
    title: pack?.title || recipe.title,
    ingredients: recipe.ingredients.map((item, i) => ({ ...item, label: pack?.ingredients?.[i] || item.name })),
    steps: recipe.steps.map((step, i) => ({
      ...step,
      text: pack?.steps?.[i] || step.instruction,
      words: recipe.language_mix?.["kn-IN"]
        ? TEXT.halwa?.kn?.words?.[i] && recipeId === "halwa" ? TEXT.halwa.kn.words[i] : step.original_words
        : pack?.words?.[i] || step.original_words,
    })),
    questions: recipe.questions_for_cook || [],
  };
}

function isAssumed(item) {
  return Boolean(item.assumed || (!item.spoken_quantity && item.estimate && /assumed/i.test(item.estimate)));
}

function plainAmount(item) {
  return String(item.estimate || "").replace(/\s*\(assumed\)\s*$/i, "");
}

function amountCell(item) {
  if (!item.spoken_quantity && !item.estimate) return COPY[state.lang].amountMissing;
  if (isAssumed(item)) return `${plainAmount(item)} ${COPY[state.lang].assumed}`;
  if (item.vague) return `${item.spoken_quantity || ""} · ${item.estimate || ""}`.replace(/^ · | · $/g, "");
  return item.estimate || item.spoken_quantity;
}

function amountHtml(item) {
  if (isAssumed(item)) {
    return `<span class="est">${esc(plainAmount(item))}</span> <span class="assumed">${esc(COPY[state.lang].assumed)}</span>`;
  }
  if (item.vague && item.estimate) return `<span class="est">${esc(item.estimate)}</span>`;
  return esc(amountCell(item));
}

function visualHtml(recipeId, step) {
  const cue = step.visual_cue;
  const frame = RECIPES[recipeId]?.frames?.[step.n];
  if (!cue && !frame) return "";
  const amount = cue?.estimated_amount ? ` ${esc(cue.estimated_amount)}${cue.is_estimate ? " (estimate)" : ""}` : "";
  return `${frame ? `<img class="thumb" src="${esc(frame)}" alt="Step ${step.n} from the video">` : ""}${cue?.visual_cue ? `<p class="seen">${esc(cue.visual_cue)}${amount}</p>` : ""}`;
}

function clipButton(recipeId, step) {
  const entry = RECIPES[recipeId];
  if (entry?.recording) {
    return `<button class="clip" type="button" data-step="${step.n}" data-recording="${esc(entry.recording)}" data-start="${step.start_s}" data-end="${step.end_s}">Play cook · step ${step.n}</button>`;
  }
  const url = entry?.clips?.[step.n];
  if (!url) return "";
  return `<button class="clip" type="button" data-step="${step.n}" data-clip="${esc(url)}">Play cook · step ${step.n}</button>`;
}

function spokenHtml(recipeId, step) {
  const entry = RECIPES[recipeId];
  const url = entry?.spoken?.[step.n];
  if (!url) return "";
  const download = entry?.spoken_download?.[step.n] || url;
  return `<button class="clip" type="button" data-step="${step.n}" data-clip="${esc(url)}">Play step · ${step.n}</button> <a class="clip" href="${esc(download)}" download="step-${step.n}.mp3">Download step ${step.n}</a>`;
}

let playingStep = null; // step whose audio is playing; null when nothing is playing
let playingFrom = null; // "voice" or "recording"

function stepAtTime(seconds) {
  const steps = RECIPES[state.recipeId]?.recipe?.steps || [];
  const hit = steps.find((step) => seconds >= Number(step.start_s) && seconds < Number(step.end_s));
  return hit ? hit.n : null;
}

function applyStepHighlight() {
  const open = state.view === "steps" ? document.querySelector("#step-list details[open]") : null;
  const active = playingStep ?? (open ? Number(open.dataset.step) : null);
  document.querySelectorAll("[data-step]").forEach((el) => {
    if (el.matches("button, a")) return;
    el.classList.toggle("playing", active != null && Number(el.dataset.step) === active);
  });
}

function setPlayingStep(n, from) {
  playingStep = Number.isFinite(n) ? n : null;
  playingFrom = playingStep == null ? null : from;
  applyStepHighlight();
}

function clearPlayingStep(from) {
  if (from && playingFrom && playingFrom !== from) return;
  playingStep = null;
  playingFrom = null;
  applyStepHighlight();
}

function showRecording(recipeId) {
  const url = RECIPES[recipeId]?.recording;
  const bar = $("recording-bar");
  const player = $("recording-player");
  bar.hidden = !url;
  if (!url) {
    player.removeAttribute("src");
    return;
  }
  if (player.getAttribute("src") !== url) player.src = url;
}

function inputTranscriptHtml(text) {
  return String(text || "").split(/\r?\n/).map((line) => {
    const timed = line.match(/^\[([^\]]+)\]\s*(.*)$/);
    if (timed) {
      return `<p class="transcript-line"><span class="transcript-time">${esc(timed[1])}</span> ${esc(timed[2])}</p>`;
    }
    return `<p class="transcript-line">${esc(line)}</p>`;
  }).join("");
}

function showInputTranscript(recipeId) {
  const wrap = $("transcript-wrap");
  const body = $("input-transcript");
  if (!wrap || !body) return;
  const entry = RECIPES[recipeId];
  const show = Boolean(entry?.job_id) && state.tab === "recipe";
  wrap.hidden = !show;
  if (!show) {
    body.innerHTML = "";
    return;
  }
  const text = String(entry.transcript || "").trim();
  body.innerHTML = text
    ? inputTranscriptHtml(text)
    : `<p class="transcript-line">The input transcript is not available for this recipe.</p>`;
}

function renderLibrary() {
  $("recipe-list").innerHTML = Object.entries(RECIPES).map(([id, entry]) => {
    const recipe = entry.recipe;
    return `
    <details class="library-card">
      <summary>
        <svg class="dish"><use href="#${dishIcon(id)}"/></svg>
        <div>
          <h3>${esc(recipe.title)}</h3>
          <p class="meta">${spokenName(recipe)} · ${recipe.steps.length} steps · ${recipe.ingredients.length} ingredients · open to preview</p>
        </div>
        <a class="open" href="#recipe/${esc(id)}">Open recipe</a>
      </summary>
      <div class="preview">
        <p>First steps</p>
        <ol>${recipe.steps.slice(0, 3).map((step) => `<li>${esc(step.instruction)}</li>`).join("")}</ol>
      </div>
    </details>`;
  }).join("");
}

function renderPaper(recipeId, recipe) {
  const copy = COPY[state.lang];
  const view = localized(recipeId, recipe);
  $("paper").innerHTML = `
    <p class="kicker">Andaaz Se · recipe sheet</p>
    <h2>${esc(view.title)}</h2>
    <p class="facts">Spoken in ${spokenName(recipe)}. ${recipe.servings ? `${esc(recipe.servings)}. ` : ""}${recipe.steps.length} steps. ${recipe.ingredients.some(isAssumed) ? "Amounts the cook did not say are assumed." : "Vague amounts stay in the cook's words."}</p>
    <h3>${copy.ingredients}</h3>
    <table class="ings">
      <thead>
        <tr>
          <th>${esc(copy.ingredients)}</th>
          <th>${esc(copy.quantity)}</th>
        </tr>
      </thead>
      <tbody>${view.ingredients.map((item) => `
      <tr>
        <td><b>${esc(item.label)}</b>${item.spoken_quantity ? `<span class="guess">${esc(item.spoken_quantity)}</span>` : ""}</td>
        <td>${amountHtml(item)}</td>
      </tr>`).join("")}</tbody>
    </table>
    <h3>${copy.method}</h3>
    <div class="method">${view.steps.map((step) => `
      <article data-step="${step.n}">
        <div class="n">${step.n}</div>
        <div>
          <p class="step-text">${esc(step.text)}</p>
          ${step.words ? `<p class="said">${esc(step.words)}</p>` : ""}
          ${step.cue ? `<p>${copy.ready}: ${esc(step.cue)}</p>` : ""}
          ${step.heat ? `<p>${copy.heat}: ${esc(step.heat)}</p>` : ""}
          ${step.time_hint ? `<p>${copy.time}: ${esc(step.time_hint)}</p>` : ""}
          ${(step.vague_notes || []).map((note) => `<p class="note">${esc(note)}</p>`).join("")}
          ${visualHtml(recipeId, step)}
          ${clipButton(recipeId, step)}
          ${spokenHtml(recipeId, step)}
        </div>
      </article>`).join("")}</div>
    <h3>${copy.ask}</h3>
    <ul>${view.questions.map((question) => `<li>${esc(question)}</li>`).join("")}</ul>
  `;
  $("paper").contentEditable = state.editing ? "true" : "false";
}

function renderSteps(recipeId, recipe) {
  const view = localized(recipeId, recipe);
  $("step-list").innerHTML = view.steps.map((step) => `
    <details data-step="${step.n}">
      <summary><span class="step-text">${step.n}. ${esc(step.text)}</span></summary>
      <div class="body">
        ${step.words ? `<p class="said">${esc(step.words)}</p>` : ""}
        ${step.cue ? `<p>Ready when: ${esc(step.cue)}</p>` : ""}
        ${(step.vague_notes || []).map((note) => `<p class="note">${esc(note)}</p>`).join("")}
        ${visualHtml(recipeId, step)}
        ${clipButton(recipeId, step)}
        ${spokenHtml(recipeId, step)}
      </div>
    </details>
  `).join("");
}

function renderAsk(recipe) {
  const questions = recipe.questions_for_cook || [];
  $("cook-questions").innerHTML = questions.map((question) => `<li>${esc(question)}</li>`).join("");
  $("whatsapp").hidden = !questions.length;
  if (questions.length) {
    const jobId = RECIPES[state.recipeId]?.job_id;
    const dish = recipe.title.replace(/\s*\(.*\)\s*$/, ""); // drop notes such as "(the name was cut off)"
    const lines = [`Questions about your ${dish} recipe:`, ...questions.map((question, i) => `${i + 1}. ${question}`)];
    if (jobId) lines.push("", `The recipe so far: ${location.origin}${location.pathname}#job=${encodeURIComponent(jobId)}`);
    $("whatsapp").href = `https://wa.me/?text=${encodeURIComponent(lines.join("\n"))}`;
  }
  renderChat();
}

function demoForJob(jobId) {
  return Object.values(DEMOS).find((demo) => demo.jobId && demo.jobId === jobId) || null;
}

function showDemoCredit(recipeId) {
  const credit = $("demo-credit");
  if (!credit) return;
  const demo = demoForJob(recipeId);
  credit.hidden = !demo;
  credit.innerHTML = demo
    ? `Video by <a href="${esc(demo.youtube)}" target="_blank" rel="noopener">${esc(demo.creator)}</a>. ${esc(demo.license)}. <a href="${esc(demo.youtube)}" target="_blank" rel="noopener">Original YouTube video</a>.`
    : "";
}

function showHome() {
  $("home-hero").hidden = false;
  $("home").hidden = false;
  $("recipe").hidden = true;
  showDemoCredit("");
}

function showRecipe(recipeId) {
  const entry = RECIPES[recipeId];
  if (!entry) return showHome();
  closeVoiceMode("leave");
  const recipe = entry.recipe;
  if (state.recipeId !== recipeId) {
    state.lang = recipe.language_mix?.["kn-IN"] ? "kn" : "en";
    state.tab = "recipe";
    state.view = "paper";
    state.editing = false;
  }
  state.recipeId = recipeId;
  $("home-hero").hidden = true;
  $("home").hidden = true;
  $("recipe").hidden = false;
  $("lang").value = state.lang;
  renderPaper(recipeId, recipe);
  renderSteps(recipeId, recipe);
  applyStepHighlight();
  renderAsk(recipe);
  showRecording(recipeId);
  showInputTranscript(recipeId);
  showDemoCredit(recipeId);
  $("paper-wrap").hidden = state.tab !== "recipe" || state.view !== "paper";
  $("steps-wrap").hidden = state.tab !== "recipe" || state.view !== "steps";
  $("ask-wrap").hidden = state.tab !== "ask";
  $("edit").textContent = state.editing ? "Done" : "Edit";
  $("view").querySelectorAll("button").forEach((item) => item.classList.toggle("on", item.dataset.view === state.view));
  document.querySelectorAll(".tabs button").forEach((item) => item.classList.toggle("on", item.dataset.tab === state.tab));
}

async function openJob(jobId) {
  if (!RECIPES[jobId]) {
    const job = await api(`jobs/${encodeURIComponent(jobId)}`);
    if (job.status !== "done") throw new Error("That recipe is still being made.");
    RECIPES[jobId] = { recipe: job.recipe, clips: job.clips || {}, frames: job.frames || {}, spoken: job.spoken || {}, spoken_download: job.spoken_download || {}, recording: job.recording || null, transcript: job.transcript || "", job_id: jobId, askPath: `jobs/${encodeURIComponent(jobId)}/ask` };
    renderLibrary();
  }
  showRecipe(jobId);
}

async function route() {
  const hash = location.hash.replace(/^#/, "") || "home";
  const jobInLink = new URLSearchParams(hash).get("job") || (hash.startsWith("job=") ? hash.slice(4) : "");
  try {
    if (jobInLink) return await openJob(jobInLink);
    if (hash.startsWith("recipe/")) {
      const id = hash.split("/")[1];
      if (RECIPES[id]) return showRecipe(id);
      if (/^\d{8}-\d{6}-[a-z0-9]+$/.test(id)) return await openJob(id);
    }
    showHome();
    if (hash === "new") $("new").scrollIntoView();
  } catch (error) {
    showHome();
    showProblem(error.message);
  }
}

$("file").onchange = async () => {
  if (voiceModeActive()) closeVoiceMode("upload");
  const recording = $("file").files[0];
  file = null;
  $("chosen").textContent = recording?.name || "mp3, m4a, wav, mp4 or webm";
  showProblem("");
  if (!recording) return;
  const format = recording.name.split(".").pop().toLowerCase();
  if (!FORMATS.includes(format)) return showProblem(`That's a .${format} file. Use an mp3, m4a, wav, mp4 or webm.`);
  if (recording.size > MAX_BYTES) return showProblem("That recording is too large. Use a file under 200 MB.");
  const minutes = await minutesLong(recording);
  if (minutes > MAX_MINUTES) return showProblem(`That recording is over ${Math.floor(minutes)} minutes long. Trim it to ${MAX_MINUTES} minutes or less.`);
  file = recording;
};

$("spoken").onchange = syncLanguageChoice;
$("english-mix").onchange = syncLanguageChoice;

$("lang").onchange = () => {
  state.lang = $("lang").value;
  if (!$("recipe").hidden) showRecipe(state.recipeId);
};

$("view").onclick = (event) => {
  const button = event.target.closest("button");
  if (!button) return;
  state.view = button.dataset.view;
  showRecipe(state.recipeId);
};

document.querySelector(".tabs").onclick = (event) => {
  const button = event.target.closest("button");
  if (!button) return;
  if (button.dataset.tab !== "ask") cancelListening();
  state.tab = button.dataset.tab;
  showRecipe(state.recipeId);
};

$("edit").onclick = () => {
  state.editing = !state.editing;
  state.tab = "recipe";
  state.view = "paper";
  showRecipe(state.recipeId);
};

$("pdf").onclick = () => {
  const recipe = RECIPES[state.recipeId].recipe;
  const view = localized(state.recipeId, recipe);
  const previous = document.title;
  state.tab = "recipe";
  state.view = "paper";
  state.editing = false;
  showRecipe(state.recipeId);
  document.title = view.title;
  window.print();
  document.title = previous;
};

function showProblem(message) {
  $("problem").textContent = message;
  $("problem").hidden = !message;
}

const STAGE_WEIGHT = { uploading: 8, transcribing: 42, writing: 22, clipping: 14, looking: 14 };
const jobProgress = {
  stage: "uploading",
  upload: 0,
  shown: 0,
  durationS: 90,
  job: null,
  polledAt: 0,
  stageStartedAt: 0,
  timer: null,
};

function expectedStageS(stage) {
  const length = Math.max(15, jobProgress.durationS || 90);
  if (stage === "uploading") return 8;
  if (stage === "transcribing") return 18 + length * 0.22;
  if (stage === "writing") return 28;
  if (stage === "clipping") return 8 + length * 0.05;
  if (stage === "looking") return 16 + length * 0.08;
  return 20;
}

function stageElapsedS() {
  if (jobProgress.stage === "uploading") return 0;
  const reported = jobProgress.job?.stage_elapsed_s;
  if (typeof reported === "number") return reported + Math.max(0, (Date.now() - jobProgress.polledAt) / 1000);
  return Math.max(0, (Date.now() - jobProgress.stageStartedAt) / 1000);
}

function stageFill(stage, elapsed) {
  if (stage === "uploading") return Math.max(0, Math.min(1, jobProgress.upload));
  const expected = expectedStageS(stage);
  const linear = expected > 0 ? elapsed / expected : 0;
  if (linear < 1) return Math.min(0.9, linear * 0.9);
  return Math.min(0.97, 0.9 + 0.07 * (1 - Math.exp(-(elapsed - expected) / expected)));
}

function remainingS() {
  const index = STAGES.findIndex((stage) => stage.id === jobProgress.stage);
  const elapsed = stageElapsedS();
  const expected = expectedStageS(jobProgress.stage);
  let left = jobProgress.stage === "uploading"
    ? expected * (1 - jobProgress.upload)
    : elapsed > expected ? Math.max(8, expected * 0.3) : Math.max(5, expected - elapsed);
  for (let i = Math.max(index, 0) + 1; i < STAGES.length; i++) left += expectedStageS(STAGES[i].id);
  return left;
}

function timeLeftText(seconds) {
  if (!Number.isFinite(seconds) || seconds <= 0) return "Estimating time left";
  if (seconds < 45) return "Less than a minute left";
  const minutes = Math.max(1, Math.round(seconds / 60));
  return minutes === 1 ? "About 1 minute left" : `About ${minutes} minutes left`;
}

function setMeter(meterId, barId, percent) {
  const value = Math.max(0, Math.min(100, Math.round(percent)));
  $(barId).style.width = `${value}%`;
  $(meterId).setAttribute("aria-valuenow", String(value));
}

function paintProgress() {
  if (!$("job-bar") || $("progress").hidden) return;
  const index = STAGES.findIndex((stage) => stage.id === jobProgress.stage);
  let done = 0;
  for (let i = 0; i < index; i++) done += STAGE_WEIGHT[STAGES[i].id] || 0;
  const current = STAGE_WEIGHT[jobProgress.stage] || 0;
  const stagePercent = stageFill(jobProgress.stage, stageElapsedS()) * 100;
  const overall = Math.min(99, done + current * (stagePercent / 100));
  jobProgress.shown = Math.max(jobProgress.shown, overall);
  const percent = Math.round(jobProgress.shown);
  setMeter("job-meter", "job-bar", percent);
  setMeter("stage-meter", "stage-bar", stagePercent);
  $("job-time").textContent = `${percent}% complete · ${timeLeftText(remainingS())}`;
}

function beginProgress(durationS) {
  jobProgress.stage = "uploading";
  jobProgress.upload = 0;
  jobProgress.shown = 0;
  jobProgress.durationS = durationS || 90;
  jobProgress.job = null;
  jobProgress.polledAt = Date.now();
  jobProgress.stageStartedAt = Date.now();
  if (jobProgress.timer) clearInterval(jobProgress.timer);
  jobProgress.timer = setInterval(paintProgress, 400);
  paintProgress();
}

function endProgress() {
  if (jobProgress.timer) clearInterval(jobProgress.timer);
  jobProgress.timer = null;
  jobProgress.job = null;
}

function showStage(id, note = "", job = null) {
  const index = STAGES.findIndex((stage) => stage.id === id);
  $("stages").innerHTML = STAGES.map((stage, i) => {
    const current = i === index;
    const label = stage.label + (current ? note : "");
    return `<li class="${current ? "current" : ""}">${esc(label)}</li>`;
  }).join("");
  $("status").textContent = STAGES[index]?.label || "Making your recipe";
  if (job) {
    jobProgress.job = job;
    jobProgress.polledAt = Date.now();
  }
  if (jobProgress.stage !== id) {
    jobProgress.stage = id;
    jobProgress.stageStartedAt = Date.now();
    if (id !== "uploading") jobProgress.upload = 1;
  }
  paintProgress();
}

class TryAgain extends Error {}

async function api(path, body) {
  const options = body && {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  };
  const response = await fetch(path, options).catch(() => {
    throw new TryAgain("Can't reach the server. Check your connection and try again.");
  });
  const payload = await response.json().catch(() => ({}));
  if (response.status === 404 && !body) throw new Error("We couldn't find that recipe. The link may be wrong.");
  if (!response.ok) {
    const detail = typeof payload.detail === "string" ? payload.detail : "";
    if (response.status < 500 && detail) throw new Error(detail);
    throw new TryAgain("Something went wrong on our side. Try again in a minute.");
  }
  return payload;
}

function upload(url, recording, contentType) {
  return new Promise((resolve, reject) => {
    const fail = () => reject(new Error("The upload didn't finish. Check your connection and try again."));
    const request = new XMLHttpRequest();
    request.open("PUT", url);
    request.setRequestHeader("Content-Type", contentType);
    request.upload.onprogress = ({ loaded, total }) => {
      const share = total ? loaded / total : 0;
      jobProgress.upload = share;
      showStage("uploading", `, ${Math.round(share * 100)}%`);
    };
    request.onload = () => {
      if (request.status < 300) {
        jobProgress.upload = 1;
        showStage("uploading", ", 100%");
        resolve();
      } else fail();
    };
    request.onerror = fail;
    request.send(recording);
  });
}

function minutesLong(recording) {
  return new Promise((resolve) => {
    const probe = new Audio(URL.createObjectURL(recording));
    probe.onloadedmetadata = () => resolve(Number.isFinite(probe.duration) ? probe.duration / 60 : null);
    probe.onerror = () => resolve(null);
    setTimeout(resolve, 4000, null);
  });
}

async function followJob(jobId) {
  for (;;) {
    try {
      const job = await api(`jobs/${encodeURIComponent(jobId)}`);
      if (job.status === "done") return job;
      if (job.status === "failed") throw new Error(job.error);
      showStage(job.status, "", job);
    } catch (error) {
      if (!(error instanceof TryAgain)) throw error;
      $("status").textContent = "Can't reach the server. Still trying…";
    }
    await new Promise((resolve) => setTimeout(resolve, 1000));
  }
}

function setDemoBusy(busy) {
  $("demo").disabled = busy;
  $("demo-options").querySelectorAll("button").forEach((button) => { button.disabled = busy; });
}

$("demo").onclick = () => {
  showProblem("");
  const open = $("demo-options").hidden;
  $("demo-options").hidden = !open;
  $("demo-note").hidden = !open;
  if (!open) {
    $("demo-wait").hidden = true;
    $("demo-wait").textContent = "";
  }
};

$("demo-options").onclick = async (event) => {
  const button = event.target.closest("[data-demo]");
  if (!button) return;
  const demo = DEMOS[button.dataset.demo];
  if (!demo) return;
  const token = ++demoWaitToken;
  showProblem("");
  setDemoBusy(true);
  $("demo-wait").hidden = false;
  try {
    for (let left = 5; left >= 1; left--) {
      if (token !== demoWaitToken) return;
      $("demo-wait").textContent = `Opening demo ${button.dataset.demo} · ${demo.language} in ${left}…`;
      await new Promise((resolve) => setTimeout(resolve, 1000));
    }
    if (token !== demoWaitToken) return;
    if (!demo.jobId) {
      throw new Error(`Demo ${button.dataset.demo} (${demo.title}) has no finished job yet.`);
    }
    $("demo-wait").textContent = `Opening demo ${button.dataset.demo} · ${demo.language}…`;
    delete RECIPES[demo.jobId];
    history.replaceState(null, "", `#job=${demo.jobId}`);
    await openJob(demo.jobId);
  } catch (error) {
    showHome();
    showProblem(error.message);
  } finally {
    if (token === demoWaitToken) {
      $("demo-wait").hidden = true;
      $("demo-wait").textContent = "";
      setDemoBusy(false);
    }
  }
};

$("new").onsubmit = async (event) => {
  event.preventDefault();
  const languages = chosenLanguages();
  showProblem("");
  if (!file) return showProblem("Choose a recording.");
  $("start").disabled = true;
  $("record").disabled = true;
  $("progress").hidden = false;
  $("hint").hidden = true;
  setOrbState("processing", "Making your recipe…");
  showEndCall(false);
  try {
    const minutes = await minutesLong(file);
    beginProgress(minutes ? minutes * 60 : 90);
    showStage("uploading");
    const started = await api("upload-url", { filename: file.name });
    await upload(started.upload_url, file, started.content_type);
    await api("jobs", { job_id: started.job_id, languages });
    kitchen.unsent = false; // the recording is in S3 now, and the recipe page links to it
    const jobId = started.job_id;
    history.replaceState(null, "", `#job=${encodeURIComponent(jobId)}`);
    showStage("transcribing");
    const job = await followJob(jobId);
    RECIPES[jobId] = { recipe: job.recipe, clips: job.clips || {}, frames: job.frames || {}, spoken: job.spoken || {}, spoken_download: job.spoken_download || {}, recording: job.recording || null, transcript: job.transcript || "", job_id: jobId, askPath: `jobs/${encodeURIComponent(jobId)}/ask` };
    renderLibrary();
    location.hash = `#recipe/${jobId}`;
  } catch (error) {
    showProblem(error.message);
  } finally {
    endProgress();
    $("progress").hidden = true;
    $("hint").hidden = false;
    $("record").disabled = false;
    if ($("record")?.dataset.state === "processing") setOrbState("idle");
    refreshLimit();
  }
};

// ---------- Recording in the kitchen ----------
// The phone records the cook while they cook; stopping sends the recording through the same steps as a chosen file.

const RECORDING_FORMATS = [
  ["audio/webm;codecs=opus", "webm"], // Chrome, Edge, Android
  ["audio/webm", "webm"],
  ["audio/mp4", "m4a"], // Safari, iPhone
  ["audio/ogg;codecs=opus", "ogg"], // Firefox
];
const SHORTEST_RECORDING_S = 15; // less than this cannot hold a recipe
const STOP_EARLY_S = 10; // stop before the length limit, so the server never measures the recording as too long
const REQUESTS_PER_RECIPE = 2; // asking for the upload link, then starting the job
const SILENCE_STOP_S = 9; // live listening display turns itself off after this long with no speech; recording keeps going
const kitchen = { recorder: null, started: 0, timer: null, wakeLock: null, starting: false, stopReason: "", unsent: false, saveUrl: null, generation: 0, waitingForGesture: false, holdOff: false, quietMs: 0, heardSpeech: false, raf: 0, watch: null, lastWatch: 0, lastSpeechAt: 0, silenceTimer: null, liveDisplayEnded: false, closeReason: "", stream: null };

function clock(seconds) {
  const whole = Math.floor(seconds);
  return `${Math.floor(whole / 60)}:${String(whole % 60).padStart(2, "0")}`;
}

function isRecording() {
  return kitchen.recorder?.state === "recording";
}

function voiceModeActive() {
  return kitchen.starting || isRecording();
}

function onLanding() {
  return !$("home-hero").hidden && !$("recorder").hidden;
}

function setOrbState(state, message = "") {
  const orb = $("record");
  if (!orb) return;
  orb.dataset.state = state;
  orb.setAttribute("aria-label",
    state === "listening" ? "Listening" :
    state === "processing" ? "Making your recipe" :
    state === "waiting" ? "Record while they cook" :
    "Record while they cook");
  const status = $("orb-status");
  if (!status) return;
  status.textContent = message;
  status.hidden = !message;
}

function showEndCall(visible) {
  if ($("end-call")) $("end-call").hidden = !visible;
}

function stopOrbWatch() {
  if (kitchen.raf) cancelAnimationFrame(kitchen.raf);
  kitchen.raf = 0;
  if (kitchen.silenceTimer) clearInterval(kitchen.silenceTimer);
  kitchen.silenceTimer = null;
  try { kitchen.watch?.source?.disconnect(); } catch {}
  kitchen.watch?.ctx?.close?.().catch(() => {});
  kitchen.watch = null;
  $("record")?.style.setProperty("--orb-level", "0");
}

function watchOrb(stream) {
  stopOrbWatch();
  kitchen.quietMs = 0;
  kitchen.heardSpeech = false;
  kitchen.liveDisplayEnded = false;
  kitchen.lastWatch = performance.now();
  kitchen.lastSpeechAt = Date.now();
  const Ctx = window.AudioContext || window.webkitAudioContext;
  if (Ctx) {
    const ctx = new Ctx();
    const source = ctx.createMediaStreamSource(stream);
    const analyser = ctx.createAnalyser();
    analyser.fftSize = 512;
    source.connect(analyser);
    const data = new Uint8Array(analyser.fftSize);
    kitchen.watch = { ctx, source, analyser };
    ctx.resume().catch(() => {});
    const tick = () => {
      if (!isRecording()) return;
      if (ctx.state !== "running") ctx.resume().catch(() => {});
      else {
        analyser.getByteTimeDomainData(data);
        let sum = 0;
        for (let i = 0; i < data.length; i++) {
          const sample = (data[i] - 128) / 128;
          sum += sample * sample;
        }
        const level = Math.sqrt(sum / data.length);
        $("record").style.setProperty("--orb-level", Math.min(1, level * 4).toFixed(3));
        if (level > 0.02) {
          kitchen.lastSpeechAt = Date.now(); // speech resets the 9-second silence timer
          kitchen.heardSpeech = true;
          if (kitchen.liveDisplayEnded && isRecording()) resumeLiveListeningDisplay();
        }
      }
      kitchen.raf = requestAnimationFrame(tick);
    };
    kitchen.raf = requestAnimationFrame(tick);
  }
  startSilenceTimer();
}

function startSilenceTimer() {
  if (kitchen.silenceTimer) clearInterval(kitchen.silenceTimer);
  kitchen.silenceTimer = setInterval(() => {
    if (!isRecording() || kitchen.liveDisplayEnded) return;
    if (Date.now() - kitchen.lastSpeechAt >= SILENCE_STOP_S * 1000) endListeningForSilence();
  }, 200);
}

function resumeLiveListeningDisplay() {
  kitchen.liveDisplayEnded = false;
  kitchen.lastSpeechAt = Date.now();
  setOrbState("listening", "Listening. Recording continues through silence.");
  startSilenceTimer();
}

function endListeningForSilence() {
  if (!isRecording() || kitchen.liveDisplayEnded) return;
  kitchen.liveDisplayEnded = true;
  if (kitchen.silenceTimer) clearInterval(kitchen.silenceTimer);
  kitchen.silenceTimer = null;
  // Silence ends only the live listening display. The MediaRecorder keeps capturing audio.
  setOrbState("idle", "Live listening ended after 9 seconds of silence. Recording is still going.");
}

function closeVoiceMode(reason = "hangup") {
  kitchen.generation += 1;
  kitchen.starting = false;
  kitchen.waitingForGesture = false;
  kitchen.holdOff = true;
  kitchen.closeReason = reason;
  stopOrbWatch();
  showEndCall(false);
  if (isRecording()) {
    const seconds = (Date.now() - kitchen.started) / 1000;
    stopRecording(reason !== "hangup" && seconds >= SHORTEST_RECORDING_S ? "leave" : "discard");
    return;
  }
  kitchen.stream?.getTracks().forEach((track) => track.stop());
  kitchen.stream = null;
  if ($("record")?.dataset.state !== "processing") {
    showRecorder(false);
    setOrbState("idle", reason === "silence" ? "Listening stopped after 9 seconds of silence." : reason === "hangup" ? "Listening stopped." : "");
  }
}

async function keepScreenOn() {
  try {
    kitchen.wakeLock = await navigator.wakeLock?.request("screen");
  } catch {
    kitchen.wakeLock = null; // not allowed or not supported: the recording still works while the page stays open
  }
}

function showRecorder(recording) {
  $("record").hidden = false;
  $("recording-now").hidden = !recording;
  $("start").hidden = recording;
  showEndCall(recording);
  if (recording) setOrbState("listening", "Listening. Recording continues through silence.");
  else if ($("record").dataset.state !== "processing") setOrbState("idle");
}

async function startRecording() {
  if (kitchen.starting || isRecording()) return; // a second tap while the microphone opens
  if ($("record")?.dataset.state === "processing") return;
  showProblem("");
  kitchen.holdOff = false;
  kitchen.starting = true;
  kitchen.waitingForGesture = false;
  const generation = ++kitchen.generation;
  $("record").disabled = true;
  showEndCall(true);
  // Ask during the click, before the /limit wait, so the browser still treats this as a user gesture.
  const streamPromise = navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: false, noiseSuppression: true } });
  try {
    await refreshLimit();
    if (generation !== kitchen.generation) {
      const stream = await streamPromise.catch(() => null);
      stream?.getTracks().forEach((track) => track.stop());
      return;
    }
    if (requestsLeft !== null && requestsLeft < REQUESTS_PER_RECIPE) {
      const stream = await streamPromise.catch(() => null);
      stream?.getTracks().forEach((track) => track.stop());
      showEndCall(false);
      return showProblem("There aren't enough AWS requests left today to make a recipe from a recording. Try again tomorrow, or record with the phone's own voice recorder and add the file then.");
    }
    let stream;
    try {
      stream = await streamPromise;
    } catch {
      if (generation !== kitchen.generation) return;
      showEndCall(false);
      setOrbState("idle");
      return showProblem("The browser didn't let this page use the microphone. Allow the microphone for this site, or choose a recording instead.");
    }
    if (generation !== kitchen.generation) {
      stream.getTracks().forEach((track) => track.stop());
      return;
    }
    kitchen.stream = stream;
    beginRecording(stream);
  } finally {
    if (generation === kitchen.generation) kitchen.starting = false;
    $("record").disabled = false;
  }
}

function beginRecording(stream) {
  const format = RECORDING_FORMATS.find(([type]) => MediaRecorder.isTypeSupported(type));
  const recorder = new MediaRecorder(stream, format ? { mimeType: format[0] } : undefined);
  const chunks = []; // this recorder's own pieces, so nothing from another recording can mix in
  recorder.ondataavailable = (event) => event.data.size && chunks.push(event.data);
  recorder.onstop = () => finishRecording(recorder, stream, chunks); // also runs if the browser stops it, e.g. the mic is unplugged
  kitchen.recorder = recorder;
  kitchen.stopReason = "";
  kitchen.started = Date.now();
  recorder.start(1000); // save a piece every second, so a long recording is not held in one buffer
  $("record-time").textContent = "0:00";
  kitchen.timer = setInterval(() => {
    const seconds = (Date.now() - kitchen.started) / 1000;
    $("record-time").textContent = clock(seconds);
    if (seconds >= MAX_MINUTES * 60 - STOP_EARLY_S) stopRecording("limit");
  }, 500);
  showRecorder(true);
  watchOrb(stream);
  keepScreenOn();
}

function stopRecording(reason) {
  kitchen.stopReason = reason;
  if (isRecording()) kitchen.recorder.stop(); // finishRecording runs once the last piece has arrived
}

function offerSave(recording) {
  if (kitchen.saveUrl) URL.revokeObjectURL(kitchen.saveUrl);
  kitchen.saveUrl = URL.createObjectURL(recording);
  $("save-recording").href = kitchen.saveUrl;
  $("save-recording").download = recording.name;
  $("save-recording").hidden = false;
}

function finishRecording(recorder, stream, chunks) {
  clearInterval(kitchen.timer);
  const seconds = (Date.now() - kitchen.started) / 1000;
  stream.getTracks().forEach((track) => track.stop());
  kitchen.stream = null;
  stopOrbWatch();
  kitchen.wakeLock?.release().catch(() => {});
  kitchen.wakeLock = null;
  showRecorder(false);
  if (kitchen.stopReason === "discard") {
    kitchen.holdOff = true;
    const silence = kitchen.closeReason === "silence";
    kitchen.closeReason = "";
    setOrbState("idle", silence ? "Listening stopped after 9 seconds of silence." : "Listening stopped.");
    return;
  }
  if (kitchen.stopReason === "silence") setOrbState("idle", "Listening stopped after 9 seconds of silence.");
  if (kitchen.stopReason === "leave") setOrbState("idle", "Listening stopped.");
  if (seconds < SHORTEST_RECORDING_S) return showProblem("That recording is too short. Record the cook for longer.");
  const type = (recorder.mimeType || chunks[0]?.type || "audio/webm").split(";")[0];
  const extension = RECORDING_FORMATS.find(([format]) => format.split(";")[0] === type)?.[1] || "webm";
  const at = new Date(kitchen.started);
  const two = (n) => String(n).padStart(2, "0");
  const stamp = `${at.getFullYear()}${two(at.getMonth() + 1)}${two(at.getDate())}-${two(at.getHours())}${two(at.getMinutes())}`; // the phone's own time
  file = new File(chunks, `kitchen-recording-${stamp}.${extension}`, { type });
  kitchen.unsent = true;
  offerSave(file); // the family keeps their own copy, even if the recipe can't be made today
  $("chosen").textContent = `Kitchen recording, ${clock(seconds)}`;
  if (kitchen.stopReason === "limit") $("chosen").textContent += `, stopped at the ${MAX_MINUTES}-minute limit`;
  if (!kitchen.stopReason || kitchen.stopReason === "silence" || kitchen.stopReason === "leave") {
    if (!kitchen.stopReason) {
      return showProblem(`The recording stopped by itself after ${clock(seconds)}. The microphone may have been switched off or disconnected. Press Make the recipe to use what was recorded.`);
    }
    return;
  }
  $("new").requestSubmit();
}

$("recorder").hidden = !(window.MediaRecorder && navigator.mediaDevices?.getUserMedia);
$("record").onclick = () => startRecording();
if ($("end-call")) $("end-call").onclick = () => closeVoiceMode("hangup");
$("record-stop").onclick = () => stopRecording("stop");
$("record-cancel").onclick = () => stopRecording("discard");
$("demo")?.addEventListener("click", () => { if (voiceModeActive()) closeVoiceMode("leave"); });
document.addEventListener("visibilitychange", () => {
  if (isRecording() && document.visibilityState === "visible") keepScreenOn(); // the screen lock is dropped when the page is hidden
});
window.addEventListener("beforeunload", (event) => {
  if (isRecording() || kitchen.unsent) event.preventDefault(); // leaving would lose a recording that isn't saved anywhere yet
});

// ---------- Talk to the recipe ----------
// One chat per recipe. A turn is typed or spoken; the answer comes back with Amazon Polly's voice and plays at once.
// Spoken questions stream to Amazon Transcribe over a WebSocket, so the words appear while the person speaks.

const chats = {}; // recipeId -> [{ question, spoken, answer, step, audio, voice, error, pending }]
const HISTORY_TURNS = 4; // earlier turns sent with a question, so follow-ups like "and how long?" make sense
let chatBusy = false;

function chatPath(entry) {
  return entry?.askPath ? entry.askPath.replace(/ask$/, "chat") : null;
}

function scriptLang(text) {
  if (/[\u0c80-\u0cff]/.test(text)) return "kn-IN";
  if (/[\u0900-\u097f]/.test(text)) return "hi-IN";
  return "en-IN";
}

function suggestions(recipe) {
  const unsaid = (recipe.ingredients || []).find((item) => !item.spoken_quantity && item.name);
  const name = unsaid?.name.split(/[,(]/)[0].trim().toLowerCase();
  return [
    "What do I need?",
    name ? `How much ${name}?` : "How much salt?",
    "How do I know it's done?",
  ];
}

function renderChat() {
  const entry = RECIPES[state.recipeId];
  const turns = chats[state.recipeId] || [];
  $("chat-log").innerHTML = turns.map((turn, i) => {
    const me = turn.question || turn.spoken
      ? `<li class="me">${esc(turn.question || "…")}${turn.spoken ? '<span class="via">Spoken</span>' : ""}</li>`
      : "";
    let bot = "";
    if (turn.pending) bot = `<li class="bot pending">${esc(turn.pending)}</li>`;
    else if (turn.error) bot = `<li class="bot error">${esc(turn.error)}</li>`;
    else if (turn.answer) {
      const step = turn.step && entry?.recipe?.steps?.some((item) => item.n === turn.step) ? turn.step : null;
      const cookQuestions = cookQuestionsFor(turn, entry?.recipe);
      const cookChoices = cookQuestions.map((question, index) => {
        const n = index + 1;
        return `<li><button type="button" data-cook-question="${n}"><span>${n}</span> ${esc(question)}</button><small>Press ${n} to ask the cook</small></li>`;
      }).join("");
      bot = `<li class="bot"><p>${esc(turn.answer)}</p>${cookChoices ? `<ol class="cook-choices">${cookChoices}</ol>` : ""}<div class="msg-actions">
        <button class="text-btn" type="button" data-replay="${i}">Hear it again</button>
        ${step && (entry.recording || entry.clips?.[step]) ? `<button class="text-btn" type="button" data-hear-step="${step}">Hear the cook say step ${step}</button>` : ""}
      </div></li>`;
    }
    return me + bot;
  }).join("");
  $("chat-log").scrollTop = $("chat-log").scrollHeight;
  $("chat-suggest").innerHTML = turns.length || !entry
    ? ""
    : suggestions(entry.recipe).map((text) => `<button type="button" data-suggest="${esc(text)}">${esc(text)}</button>`).join("");
  const lang = entry?.recipe?.language_mix?.["kn-IN"] ? "kn-IN" : "auto";
  if ($("chat-lang").dataset.recipe !== state.recipeId) {
    $("chat-lang").value = lang;
    $("chat-lang").dataset.recipe = state.recipeId;
  }
}

function playAnswer(turn) {
  stopSpokenAnswer();
  voice.pause();
  if (turn.audio) {
    spokenVoice.src = `data:audio/mpeg;base64,${turn.audio}`;
    spokenVoice.play().catch(() => speakWithBrowser(turn.answer, scriptLang(turn.answer)));
  } else {
    speakWithBrowser(turn.answer, scriptLang(turn.answer)); // Polly has no Kannada voice; the phone's own voice reads it
  }
}

function chatSpeechEnded() {
  if ($("hands-free").checked && state.tab === "ask" && !$("recipe").hidden && !chatBusy && !ear.active && !ear.starting && !ear.finishing) {
    setTimeout(startListening, 400);
  }
}
spokenVoice.onended = () => {
  if (spokenVoice.src.startsWith("data:audio/mpeg")) chatSpeechEnded();
};

function cookQuestionsFor(turn, recipe) {
  if (!turn?.answer || !/ask the cook/i.test(turn.answer)) return [];
  return (recipe?.questions_for_cook || []).map((question) => String(question).trim()).filter(Boolean);
}

function latestCookQuestions() {
  const entry = RECIPES[state.recipeId];
  const turns = chats[state.recipeId] || [];
  for (let i = turns.length - 1; i >= 0; i--) {
    const questions = cookQuestionsFor(turns[i], entry?.recipe);
    if (questions.length) return questions;
  }
  return [];
}

function askCookQuestion(number) {
  const questions = latestCookQuestions();
  if (!questions[number - 1] || chatBusy || ear.finishing) return;
  unlockAudio();
  sendChat({ question: questions[number - 1], cookQuestion: number });
}

async function sendChat({ question = "", audio = null, cookQuestion = null }) {
  const entry = RECIPES[state.recipeId];
  const recipeId = state.recipeId;
  const turns = (chats[recipeId] ||= []);
  const turn = { question, spoken: Boolean(audio) || ear.lastWasSpoken, pending: audio ? "Writing down your question…" : "Looking through the recipe…" };
  ear.lastWasSpoken = false;
  showListening("");
  turns.push(turn);
  $("ask-text").value = "";
  renderChat();
  const path = chatPath(entry);
  if (!path) {
    Object.assign(turn, { pending: null, error: "Chat works on the baby corn sample and on recipes you make from a recording. This one is a design preview." });
    return renderChat();
  }
  chatBusy = true;
  $("ask-send").disabled = true;
  try {
    const history = turns.slice(0, -1).filter((item) => item.answer).slice(-HISTORY_TURNS).map((item) => ({ question: item.question.slice(0, 400), answer: item.answer.slice(0, 600) }));
    const body = { language: $("chat-lang").value, history, speak: $("speak-answers").checked };
    if (cookQuestion) body.cook_question = cookQuestion;
    else if (audio) body.audio = audio;
    else body.question = question;
    const result = await api(path, body);
    Object.assign(turn, { pending: null, question: result.question, answer: result.answer, step: result.step, audio: result.audio });
    if (state.recipeId === recipeId) {
      renderChat();
      if ($("speak-answers").checked) playAnswer(turn);
      else setTimeout(chatSpeechEnded); // nothing to wait for, so hands-free listens again now
    }
  } catch (error) {
    Object.assign(turn, { pending: null, error: error.message });
    if (!turn.question) turn.question = "";
    renderChat();
    setTimeout(chatSpeechEnded);
  } finally {
    chatBusy = false;
    $("ask-send").disabled = false;
    refreshLimit();
  }
}

$("ask-form").onsubmit = (event) => {
  event.preventDefault();
  if (ear.active) stopListening();
  const question = $("ask-text").value.trim();
  if (!question || chatBusy || ear.finishing) return;
  unlockAudio();
  sendChat({ question });
};

$("chat-log").onclick = (event) => {
  const replay = event.target.closest("[data-replay]");
  if (replay) return playAnswer((chats[state.recipeId] || [])[Number(replay.dataset.replay)]);
  const step = event.target.closest("[data-hear-step]");
  if (step) hearStep(Number(step.dataset.hearStep));
  const cook = event.target.closest("[data-cook-question]");
  if (cook) askCookQuestion(Number(cook.dataset.cookQuestion));
};

document.addEventListener("keydown", (event) => {
  if (state.tab !== "ask" || $("recipe").hidden || event.ctrlKey || event.metaKey || event.altKey) return;
  if (event.target.closest?.("input, textarea, select")) return;
  if (!/^[1-9]$/.test(event.key)) return;
  const number = Number(event.key);
  if (!latestCookQuestions()[number - 1]) return;
  event.preventDefault();
  askCookQuestion(number);
});

$("chat-suggest").onclick = (event) => {
  const chip = event.target.closest("[data-suggest]");
  if (!chip || chatBusy || ear.finishing) return;
  unlockAudio();
  sendChat({ question: chip.dataset.suggest });
};

// iPhones only let a page play sound it started from a tap, so the first tap plays a moment of silence
// on the same player the answers use.
let audioUnlocked = false;
function unlockAudio() {
  if (audioUnlocked || !spokenVoice.paused) return;
  audioUnlocked = true;
  spokenVoice.src = URL.createObjectURL(new Blob([wavFile(new Int16Array(1600))], { type: "audio/wav" }));
  spokenVoice.play().catch(() => { audioUnlocked = false; });
}

// ----- Amazon Transcribe streaming: the AWS event-stream format, written by hand -----

const CRC_TABLE = (() => {
  const table = new Uint32Array(256);
  for (let n = 0; n < 256; n++) {
    let c = n;
    for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
    table[n] = c >>> 0;
  }
  return table;
})();

function crc32(bytes, end = bytes.length) {
  let c = 0xffffffff;
  for (let i = 0; i < end; i++) c = CRC_TABLE[(c ^ bytes[i]) & 0xff] ^ (c >>> 8);
  return (c ^ 0xffffffff) >>> 0;
}

const AUDIO_EVENT_HEADERS = (() => {
  const text = new TextEncoder();
  const parts = Object.entries({ ":content-type": "application/octet-stream", ":event-type": "AudioEvent", ":message-type": "event" }).map(([name, value]) => {
    const n = text.encode(name), v = text.encode(value);
    const part = new Uint8Array(1 + n.length + 3 + v.length);
    const view = new DataView(part.buffer);
    part[0] = n.length;
    part.set(n, 1);
    part[1 + n.length] = 7; // a string value
    view.setUint16(2 + n.length, v.length);
    part.set(v, 4 + n.length);
    return part;
  });
  const all = new Uint8Array(parts.reduce((sum, part) => sum + part.length, 0));
  parts.reduce((at, part) => (all.set(part, at), at + part.length), 0);
  return all;
})();

function audioEvent(pcm) {
  const total = 12 + AUDIO_EVENT_HEADERS.length + pcm.length + 4;
  const frame = new Uint8Array(total);
  const view = new DataView(frame.buffer);
  view.setUint32(0, total);
  view.setUint32(4, AUDIO_EVENT_HEADERS.length);
  view.setUint32(8, crc32(frame, 8));
  frame.set(AUDIO_EVENT_HEADERS, 12);
  frame.set(pcm, 12 + AUDIO_EVENT_HEADERS.length);
  view.setUint32(total - 4, crc32(frame, total - 4));
  return frame;
}

const HEADER_SIZES = { 0: 0, 1: 0, 2: 1, 3: 2, 4: 4, 5: 8, 8: 8, 9: 16 };

function readEvent(buffer) {
  const view = new DataView(buffer);
  const bytes = new Uint8Array(buffer);
  const total = view.getUint32(0);
  const headersEnd = 12 + view.getUint32(4);
  const text = new TextDecoder();
  const headers = {};
  for (let i = 12; i < headersEnd;) {
    const name = text.decode(bytes.subarray(i + 1, i + 1 + bytes[i]));
    i += 1 + bytes[i];
    const type = bytes[i++];
    if (type === 6 || type === 7) {
      const length = view.getUint16(i);
      headers[name] = text.decode(bytes.subarray(i + 2, i + 2 + length));
      i += 2 + length;
    } else {
      i += HEADER_SIZES[type] ?? Infinity;
    }
  }
  return { headers, body: text.decode(bytes.subarray(headersEnd, total - 4)) };
}

// ----- The microphone: 16 kHz PCM, end-of-speech detection, live captions -----

const QUIET_TO_STOP_S = 1.3; // this long of quiet after speaking ends the question
const WAIT_FOR_SPEECH_S = 8;
const LONGEST_QUESTION_S = 25;
const ear = { active: false, starting: false, finishing: false, generation: 0, ctx: null, stream: null, node: null, socket: null, pcm: [], sent: 0, link: null, linkPromise: null, linkLanguage: null,
  streamingOff: false, failed: false, heard: false, quietS: 0, noise: 0, elapsedS: 0, finals: [], partial: "", lastWasSpoken: false };

function toPcm16(input, rate) {
  const ratio = rate / 16000;
  const length = Math.floor(input.length / ratio);
  const out = new Uint8Array(length * 2);
  const view = new DataView(out.buffer);
  for (let i = 0; i < length; i++) {
    const from = Math.floor(i * ratio), to = Math.max(from + 1, Math.floor((i + 1) * ratio));
    let sum = 0;
    for (let j = from; j < to; j++) sum += input[j];
    const sample = Math.max(-1, Math.min(1, sum / (to - from)));
    view.setInt16(i * 2, sample < 0 ? sample * 0x8000 : sample * 0x7fff, true);
  }
  return out;
}

function wavFile(samples) {
  const pcm = samples instanceof Uint8Array ? samples : new Uint8Array(samples.buffer);
  const file = new Uint8Array(44 + pcm.length);
  const view = new DataView(file.buffer);
  const ascii = (at, word) => [...word].forEach((ch, i) => (file[at + i] = ch.charCodeAt(0)));
  ascii(0, "RIFF"); view.setUint32(4, 36 + pcm.length, true); ascii(8, "WAVE");
  ascii(12, "fmt "); view.setUint32(16, 16, true); view.setUint16(20, 1, true); view.setUint16(22, 1, true);
  view.setUint32(24, 16000, true); view.setUint32(28, 32000, true); view.setUint16(32, 2, true); view.setUint16(34, 16, true);
  ascii(36, "data"); view.setUint32(40, pcm.length, true);
  file.set(pcm, 44);
  return file;
}

function base64(bytes) {
  let binary = "";
  for (let i = 0; i < bytes.length; i += 0x8000) binary += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
  return btoa(binary);
}

function showListening(text) {
  $("listening").hidden = !text;
  $("listening").textContent = text || "";
}

async function streamingLink() {
  const language = $("chat-lang").value;
  if (ear.link && ear.link.until > Date.now() && ear.link.language === language) return ear.link.url;
  if (!ear.linkPromise || ear.linkLanguage !== language) {
    ear.linkLanguage = language;
    ear.linkPromise = api("listen-url", { language })
      .then((result) => (ear.link = { url: result.url, until: Date.now() + 4 * 60 * 1000, language }).url)
      .finally(() => { if (ear.linkLanguage === language) ear.linkPromise = null; });
  }
  return ear.linkPromise;
}

function openStream() {
  if (ear.streamingOff || ear.socket) return;
  if (ear.link && ear.link.language !== $("chat-lang").value) ear.link = null;
  const generation = ear.generation;
  ear.socket = "opening";
  streamingLink().then((url) => {
    if (generation !== ear.generation || (!ear.active && !ear.finishing)) return;
    const socket = new WebSocket(url);
    socket.binaryType = "arraybuffer";
    ear.socket = socket;
    socket.onopen = () => {
      for (; ear.sent < ear.pcm.length; ear.sent++) socket.send(audioEvent(ear.pcm[ear.sent]));
      if (!ear.active) socket.send(audioEvent(new Uint8Array(0)));
    };
    socket.onmessage = (message) => {
      const { headers, body } = readEvent(message.data);
      if (headers[":message-type"] !== "event") {
        ear.failed = true;
        console.warn("Transcribe streaming:", headers[":exception-type"], body);
        return;
      }
      for (const result of JSON.parse(body).Transcript?.Results || []) {
        const words = result.Alternatives?.[0]?.Transcript || "";
        if (result.IsPartial) ear.partial = words;
        else { ear.finals.push(words); ear.partial = ""; }
      }
      $("ask-text").value = [...ear.finals, ear.partial].join(" ").trim();
    };
    socket.onerror = () => { ear.failed = true; };
    socket.onclose = () => { if (!ear.finals.length && !ear.partial) ear.failed = true; ear.closed?.(); };
  }).catch((error) => {
    if (generation !== ear.generation) return;
    ear.failed = true;
    ear.linkError = error.message;
  });
}

async function startListening() {
  if (ear.active) return stopListening();
  if (chatBusy || ear.starting || ear.finishing) return;
  unlockAudio();
  stopSpokenAnswer();
  voice.pause();
  ear.starting = true;
  const generation = ++ear.generation;
  // Start the audio engine inside the tap itself; iPhones won't start it later.
  ear.ctx ||= new (window.AudioContext || window.webkitAudioContext)();
  const resumed = ear.ctx.resume().catch(() => {});
  let stream;
  try {
    stream = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true } });
  } catch {
    ear.starting = false;
    return showListening("The browser didn't let this page use the microphone. Allow the microphone for this site, or type your question.");
  }
  if (generation !== ear.generation) {
    stream.getTracks().forEach((track) => track.stop());
    ear.starting = false;
    return;
  }
  await resumed;
  ear.starting = false;
  Object.assign(ear, { active: true, stream, pcm: [], sent: 0, socket: null, failed: false, heard: false, quietS: 0, noise: 0, elapsedS: 0, finals: [], partial: "", linkError: "" });
  const source = ear.ctx.createMediaStreamSource(stream);
  const node = ear.ctx.createScriptProcessor(4096, 1, 1);
  const mute = ear.ctx.createGain();
  mute.gain.value = 0;
  source.connect(node);
  node.connect(mute);
  mute.connect(ear.ctx.destination);
  ear.node = node;
  ear.source = source;
  node.onaudioprocess = (event) => {
    if (!ear.active) return;
    const input = event.inputBuffer.getChannelData(0);
    const seconds = input.length / ear.ctx.sampleRate;
    let power = 0;
    for (let i = 0; i < input.length; i++) power += input[i] * input[i];
    const level = Math.sqrt(power / input.length);
    ear.elapsedS += seconds;
    if (ear.elapsedS < 0.35 && level < 0.015) ear.noise = Math.max(ear.noise, level);
    const loud = level > Math.max(0.015, ear.noise * 2.5);
    const pcm = toPcm16(input, ear.ctx.sampleRate);
    ear.pcm.push(pcm);
    if (loud && !ear.heard) {
      ear.heard = true;
      openStream(); // ask for the streaming link only once someone speaks, so silence costs nothing
    }
    if (ear.socket?.readyState === WebSocket.OPEN) for (; ear.sent < ear.pcm.length; ear.sent++) ear.socket.send(audioEvent(ear.pcm[ear.sent]));
    ear.quietS = loud ? 0 : ear.quietS + seconds;
    if (ear.heard && ear.quietS >= QUIET_TO_STOP_S) stopListening();
    else if (!ear.heard && ear.elapsedS >= WAIT_FOR_SPEECH_S) stopListening();
    else if (ear.elapsedS >= LONGEST_QUESTION_S) stopListening();
  };
  $("mic").classList.add("on");
  $("mic").setAttribute("aria-label", "Stop listening");
  $("ask-text").value = "";
  showListening("Listening… ask your question");
}

function cancelListening() {
  ear.generation += 1;
  ear.starting = false;
  ear.finishing = false;
  if (ear.active) {
    ear.active = false;
    ear.node.onaudioprocess = null;
    ear.source.disconnect();
    ear.node.disconnect();
    ear.stream.getTracks().forEach((track) => track.stop());
  }
  if (ear.socket && ear.socket !== "opening" && ear.socket.readyState <= WebSocket.OPEN) ear.socket.close();
  ear.socket = null;
  $("mic").classList.remove("on");
  $("mic").setAttribute("aria-label", "Ask by voice");
  showListening("");
}

async function stopListening() {
  if (!ear.active || ear.finishing) return;
  ear.finishing = true;
  ear.active = false;
  ear.node.onaudioprocess = null;
  ear.source.disconnect();
  ear.node.disconnect();
  ear.stream.getTracks().forEach((track) => track.stop());
  $("mic").classList.remove("on");
  $("mic").setAttribute("aria-label", "Ask by voice");
  if (!ear.heard) {
    ear.finishing = false;
    showListening("I didn't hear a question. Tap the mic and try again, or type it.");
    if ($("hands-free").checked) chatSpeechEnded();
    return;
  }
  showListening("Writing down your question…");
  const socket = ear.socket;
  if (socket && socket !== "opening" && socket.readyState === WebSocket.OPEN) {
    for (; ear.sent < ear.pcm.length; ear.sent++) socket.send(audioEvent(ear.pcm[ear.sent]));
    socket.send(audioEvent(new Uint8Array(0))); // tells Transcribe the question is over; it sends the last words and closes
  }
  // Wait for Transcribe's last words, or for the streaming link to fail.
  await new Promise((resolve) => {
    const done = () => { clearTimeout(timer); clearInterval(check); resolve(); };
    const timer = setTimeout(done, 4000);
    const finished = () => ear.finals.length && !ear.partial; // Transcribe already sent the last words
    const check = setInterval(() => { if (finished() || (ear.failed && !ear.partial)) done(); }, 100);
    ear.closed = done;
    if (!socket || finished() || (socket !== "opening" && socket.readyState === WebSocket.CLOSED)) done(); // nothing to wait for
  });
  ear.generation += 1; // a streaming link that arrives after this belongs to the next question
  ear.closed = null;
  if (ear.socket && ear.socket !== "opening" && ear.socket.readyState <= WebSocket.OPEN) ear.socket.close();
  ear.socket = null;
  showListening("");
  const words = [...ear.finals, ear.partial].join(" ").trim();
  try {
    if (words) {
      ear.lastWasSpoken = true;
      return await sendChat({ question: words.slice(0, 400) });
    }
    if (ear.linkError && /AWS requests/.test(ear.linkError)) return showListening(ear.linkError);
    // Streaming wasn't available, so send the recorded question and let Transcribe write it down on the server.
    ear.streamingOff ||= ear.failed; // later questions go straight to the server
    const pcm = new Uint8Array(ear.pcm.reduce((sum, part) => sum + part.length, 0));
    ear.pcm.reduce((at, part) => (pcm.set(part, at), at + part.length), 0);
    await sendChat({ audio: base64(wavFile(pcm)) });
  } finally {
    ear.finishing = false;
  }
}

$("mic").hidden = !(navigator.mediaDevices?.getUserMedia && (window.AudioContext || window.webkitAudioContext) && window.WebSocket);
$("mic").onclick = startListening;
$("chat-lang").onchange = () => { ear.link = null; ear.linkPromise = null; ear.linkLanguage = null; };
window.addEventListener("hashchange", () => { if (ear.active || ear.starting) cancelListening(); });

function stopSpokenAnswer() {
  speechSynthesis.cancel();
  spokenVoice.pause();
}

function speakWithBrowser(text, lang = "en-IN") {
  const spoken = new SpeechSynthesisUtterance(text);
  spoken.lang = lang;
  spoken.onend = () => chatSpeechEnded();
  speechSynthesis.speak(spoken);
}

async function refreshLimit() {
  try {
    const info = await (await fetch("limit", { cache: "no-store" })).json();
    if (info.max_minutes) {
      MAX_MINUTES = info.max_minutes;
      $("hint").textContent = `A recording of up to ${MAX_MINUTES} minutes that you made, or have permission to use.`;
    }
    requestsLeft = info.limit ? info.remaining : null;
    if (!info.limit) {
      $("limit-note").hidden = true;
      return;
    }
    $("limit-note").hidden = false;
    $("limit-note").textContent = `${info.remaining} of ${info.limit} AWS requests left today for everyone.`;
    $("start").disabled = info.remaining <= 0;
  } catch {
    $("limit-note").textContent = "This site allows a limited number of AWS requests a day for everyone.";
  }
}

let stopAt = null;

function playOriginal(url, start = 0, end = null, stepN = null) {
  const player = $("recording-player");
  voice.pause();
  stopSpokenAnswer();
  if (player.getAttribute("src") !== url) player.src = url;
  const begin = () => {
    player.currentTime = start || 0;
    stopAt = end;
    setPlayingStep(stepN ?? stepAtTime(start || 0), "recording");
    player.play();
  };
  if (player.readyState >= 1) begin();
  else player.onloadedmetadata = begin;
}

$("play-all").onclick = () => {
  const url = RECIPES[state.recipeId]?.recording;
  if (!url) return;
  const player = $("recording-player");
  if (!player.paused && stopAt == null) {
    player.pause();
    return;
  }
  playOriginal(url, 0, null);
};

$("recording-player").ontimeupdate = () => {
  const player = $("recording-player");
  if (stopAt != null && player.currentTime >= stopAt) {
    player.pause();
    stopAt = null;
    clearPlayingStep("recording");
    return;
  }
  if (!player.paused && playingFrom === "recording" && stopAt == null) {
    setPlayingStep(stepAtTime(player.currentTime), "recording");
  }
};

$("recording-player").onpause = () => {
  if ($("recording-player").paused) clearPlayingStep("recording");
};
$("recording-player").onended = () => clearPlayingStep("recording");

voice.onended = () => clearPlayingStep("voice");
voice.onpause = () => {
  if (voice.paused) clearPlayingStep("voice");
};

function hearStep(n) {
  const entry = RECIPES[state.recipeId];
  const step = entry?.recipe?.steps?.find((item) => item.n === n);
  if (entry?.recording && step) {
    playOriginal(entry.recording, step.start_s, step.end_s, n);
    return;
  }
  const url = entry?.clips?.[n];
  if (!url) return;
  stopSpokenAnswer();
  $("recording-player").pause();
  setPlayingStep(n, "voice");
  voice.src = url;
  voice.play().catch(() => clearPlayingStep("voice"));
}

document.body.onclick = (event) => {
  const clip = event.target.closest("[data-clip], [data-recording]");
  if (!clip) return;
  if (clip.dataset.recording) {
    playOriginal(clip.dataset.recording, Number(clip.dataset.start), Number(clip.dataset.end), Number(clip.dataset.step));
    return;
  }
  stopSpokenAnswer();
  $("recording-player").pause();
  setPlayingStep(Number(clip.dataset.step), "voice");
  voice.src = clip.dataset.clip;
  voice.play().catch(() => clearPlayingStep("voice"));
}

$("step-list").addEventListener("toggle", (event) => {
  const item = event.target.closest("details");
  if (!item || playingStep != null) return;
  if (item.open) {
    document.querySelectorAll("#step-list details[open]").forEach((other) => {
      if (other !== item) other.open = false;
    });
  }
  applyStepHighlight();
}, true);

window.onhashchange = route;

Promise.all([
  fetch("sample/recipe.json?v=paper6").then((response) => response.json()),
  fetch("design/halwa.json?v=paper6").then((response) => response.json()),
]).then(([baby, halwa]) => {
  RECIPES["baby-corn"] = { recipe: baby.recipe, clips: baby.clips || {}, recording: "sample/recording.m4a", job_id: null, askPath: "sample/ask" };
  RECIPES.halwa = { recipe: halwa, clips: {}, recording: "sample/halwa.m4a", job_id: null, askPath: null };
  renderLibrary();
  route();
});

refreshLimit();
loadLanguages();
