const RECIPES = {};
const COPY = {
  en: { ingredients: "Ingredients", method: "Method", ask: "Ask the cook", amountMissing: "amount not said", ready: "Ready when", heat: "Heat", time: "Time" },
  hi: { ingredients: "सामग्री", method: "विधि", ask: "रसोइये से पूछें", amountMissing: "मात्रा नहीं बताई", ready: "तैयार जब", heat: "आँच", time: "समय" },
  kn: { ingredients: "ಪದಾರ್ಥಗಳು", method: "ವಿಧಾನ", ask: "ಅಡುಗೆಯವರನ್ನು ಕೇಳಿ", amountMissing: "ಪ್ರಮಾಣ ಹೇಳಿಲ್ಲ", ready: "ಸಿದ್ಧ ಯಾವಾಗ", heat: "ಉರಿ", time: "ಸಮಯ" },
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

const state = { recipeId: "baby-corn", lang: "en", view: "paper", tab: "recipe", editing: false };
const voice = new Audio();

function $(id) { return document.getElementById(id); }

function spokenName(recipe) {
  return recipe.language_mix["kn-IN"] ? "Kannada" : "Hindi";
}

function localized(recipeId, recipe) {
  const pack = TEXT[recipeId]?.[state.lang];
  return {
    title: pack?.title || recipe.title,
    ingredients: recipe.ingredients.map((item, i) => ({ ...item, label: pack?.ingredients?.[i] || item.name })),
    steps: recipe.steps.map((step, i) => ({
      ...step,
      text: pack?.steps?.[i] || step.instruction,
      words: recipe.language_mix["kn-IN"]
        ? TEXT.halwa.kn.words[i] || step.original_words
        : pack?.words?.[i] || step.original_words,
    })),
    questions: recipe.questions_for_cook,
  };
}

function amountCell(item) {
  if (!item.spoken_quantity && !item.estimate) return COPY[state.lang].amountMissing;
  if (item.vague) return `${item.spoken_quantity || ""} · ${item.estimate || ""}`.replace(/^ · | · $/g, "");
  return item.estimate || item.spoken_quantity;
}

function clipButton(recipeId, step) {
  if (recipeId !== "baby-corn") return "";
  return `<button class="clip" type="button" data-clip="../sample/step-${step.n}.mp3">Play cook · step ${step.n}</button>`;
}

function renderLibrary() {
  $("recipe-list").innerHTML = Object.entries(RECIPES).map(([id, recipe]) => `
    <details class="library-card">
      <summary>
        <svg class="dish"><use href="#${id === "halwa" ? "i-halwa" : "i-corn"}"/></svg>
        <div>
          <h3>${recipe.title}</h3>
          <p class="meta">${spokenName(recipe)} · ${recipe.steps.length} steps · ${recipe.ingredients.length} ingredients · open to preview</p>
        </div>
        <a class="open" href="#recipe/${id}">Open recipe</a>
      </summary>
      <div class="preview">
        <p>First steps</p>
        <ol>${recipe.steps.slice(0, 3).map((step) => `<li>${step.instruction}</li>`).join("")}</ol>
      </div>
    </details>
  `).join("");
}

function renderPaper(recipeId, recipe) {
  const copy = COPY[state.lang];
  const view = localized(recipeId, recipe);
  $("paper").innerHTML = `
    <p class="kicker">Andaaz Se · recipe sheet</p>
    <h2>${view.title}</h2>
    <p class="facts">Spoken in ${spokenName(recipe)}. ${recipe.steps.length} steps. Vague amounts stay in the cook's words.</p>
    <h3>${copy.ingredients}</h3>
    <table class="ings">${view.ingredients.map((item) => `
      <tr>
        <td><b>${item.label}</b>${item.spoken_quantity ? `<span class="guess">${item.spoken_quantity}</span>` : ""}</td>
        <td>${item.vague && item.estimate ? `<span class="est">${item.estimate}</span>` : amountCell(item)}</td>
      </tr>`).join("")}</table>
    <h3>${copy.method}</h3>
    <div class="method">${view.steps.map((step) => `
      <article>
        <div class="n">${step.n}</div>
        <div>
          <p>${step.text}</p>
          ${step.words ? `<p class="said">${step.words}</p>` : ""}
          ${step.cue ? `<p>${copy.ready}: ${step.cue}</p>` : ""}
          ${step.heat ? `<p>${copy.heat}: ${step.heat}</p>` : ""}
          ${step.time_hint ? `<p>${copy.time}: ${step.time_hint}</p>` : ""}
          ${(step.vague_notes || []).map((note) => `<p class="note">${note}</p>`).join("")}
          ${clipButton(recipeId, step)}
        </div>
      </article>`).join("")}</div>
    <h3>${copy.ask}</h3>
    <ul>${view.questions.map((question) => `<li>${question}</li>`).join("")}</ul>
  `;
  $("paper").contentEditable = state.editing ? "true" : "false";
}

function renderSteps(recipeId, recipe) {
  const view = localized(recipeId, recipe);
  $("step-list").innerHTML = view.steps.map((step) => `
    <details>
      <summary>${step.n}. ${step.text}</summary>
      <div class="body">
        ${step.words ? `<p class="said">${step.words}</p>` : ""}
        ${step.cue ? `<p>Ready when: ${step.cue}</p>` : ""}
        ${(step.vague_notes || []).map((note) => `<p class="note">${note}</p>`).join("")}
        ${clipButton(recipeId, step)}
      </div>
    </details>
  `).join("");
}

function renderAsk(recipe) {
  $("cook-questions").innerHTML = recipe.questions_for_cook.map((question) => `<li>${question}</li>`).join("");
  $("answer").hidden = true;
}

function showHome() {
  $("home").hidden = false;
  $("recipe").hidden = true;
}

function showRecipe(recipeId) {
  const recipe = RECIPES[recipeId];
  if (!recipe) return showHome();
  if (state.recipeId !== recipeId) {
    state.lang = recipe.language_mix["kn-IN"] ? "kn" : "en";
    state.tab = "recipe";
    state.view = "paper";
    state.editing = false;
  }
  state.recipeId = recipeId;
  $("home").hidden = true;
  $("recipe").hidden = false;
  $("lang").value = state.lang;
  renderPaper(recipeId, recipe);
  renderSteps(recipeId, recipe);
  renderAsk(recipe);
  $("paper-wrap").hidden = state.tab !== "recipe" || state.view !== "paper";
  $("steps-wrap").hidden = state.tab !== "recipe" || state.view !== "steps";
  $("ask-wrap").hidden = state.tab !== "ask";
  $("edit").textContent = state.editing ? "Done" : "Edit";
}

function route() {
  const hash = location.hash.replace(/^#/, "") || "home";
  if (hash.startsWith("recipe/")) showRecipe(hash.split("/")[1]);
  else showHome();
}

document.querySelectorAll("input[name=source]").forEach((input) => {
  input.onchange = () => {
    const youtube = input.value === "youtube" && input.checked;
    $("youtube-field").hidden = !youtube;
    $("file-field").hidden = youtube;
  };
});

$("file").onchange = () => {
  $("chosen").textContent = $("file").files[0]?.name || "mp3, m4a, wav or mp4";
};

$("new").onsubmit = (event) => {
  event.preventDefault();
  const spoken = new FormData(event.target).get("spoken");
  location.hash = spoken === "kn" ? "#recipe/halwa" : "#recipe/baby-corn";
};

$("lang").onchange = () => {
  state.lang = $("lang").value;
  showRecipe(state.recipeId);
};

$("view").onclick = (event) => {
  const button = event.target.closest("button");
  if (!button) return;
  state.view = button.dataset.view;
  $("view").querySelectorAll("button").forEach((item) => item.classList.toggle("on", item === button));
  showRecipe(state.recipeId);
};

document.querySelector(".tabs").onclick = (event) => {
  const button = event.target.closest("button");
  if (!button) return;
  state.tab = button.dataset.tab;
  document.querySelectorAll(".tabs button").forEach((item) => item.classList.toggle("on", item === button));
  showRecipe(state.recipeId);
};

$("edit").onclick = () => {
  state.editing = !state.editing;
  state.tab = "recipe";
  state.view = "paper";
  showRecipe(state.recipeId);
};

$("pdf").onclick = () => {
  const recipe = RECIPES[state.recipeId];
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

$("ask-form").onsubmit = (event) => {
  event.preventDefault();
  const question = $("ask-text").value.trim();
  if (!question) return;
  $("answer").hidden = false;
  $("answer").textContent = state.recipeId === "halwa"
    ? "The cook said “ruchige takka uppu swalpa”, a little salt to taste. The estimate is a pinch to 1 tsp for this batch. Ask the cook for the exact amount."
    : "The cook said “thoda sa” namak for the boiled baby corn. The estimate is 1/4 to 1/2 tsp. The boiling-water salt was not said, so ask the cook.";
};

document.body.onclick = (event) => {
  const clip = event.target.closest("[data-clip]");
  if (!clip) return;
  voice.src = clip.dataset.clip;
  voice.play();
};

window.onhashchange = route;

Promise.all([
  fetch("../sample/recipe.json?v=design1").then((response) => response.json()),
  fetch("halwa.json?v=design1").then((response) => response.json()),
]).then(([baby, halwa]) => {
  RECIPES["baby-corn"] = baby.recipe;
  RECIPES.halwa = halwa;
  renderLibrary();
  route();
});
