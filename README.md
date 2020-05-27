TO do OCR, we have to install tesseract

FOR MAC

1. brew list tesseract 

2. wget https://github.com/tesseract-ocr/tessdata/raw/master/eng.traineddata

3. brew install tesseract

/usr/local/Cellar/tesseract/4.1.0/bin/tesseract

/usr/local/Cellar/tesseract/4.1.0/include/tesseract/ (19 files)

/usr/local/Cellar/tesseract/4.1.0/lib/libtesseract.4.dylib

/usr/local/Cellar/tesseract/4.1.0/lib/pkgconfig/tesseract.pc

/usr/local/Cellar/tesseract/4.1.0/lib/ (2 other files)

/usr/local/Cellar/tesseract/4.1.0/share/tessdata/ (35 files) <--- note here


4. mv eng.traineddata /usr/local/Cellar/tesseract/4.1.0/share/tessdata/

FOR UBUNTU

1. sudo port install tesseract

2. wget https://github.com/tesseract-ocr/tessdata/raw/master/eng.traineddata

3. mv eng.traineddata /usr/local/share/tessdata/


