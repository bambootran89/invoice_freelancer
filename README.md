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

	1. install: https://notesalexp.org/tesseract-ocr/
	
	Tesseract 5.x
	
	1. Open a terminal and install apt-transport-https
	
	sudo apt-get install apt-transport-https
	
	2. Open /etc/apt/sources.list
        
        2.1. Debian
       
        Add this line for Stretch: deb https://notesalexp.org/tesseract-ocr-dev/stretch/ stretch main
        
        Add this line for Buster: deb https://notesalexp.org/tesseract-ocr-dev/buster/ buster main
        
        Add this line for Bullseye: deb https://notesalexp.org/tesseract-ocr-dev/bullseye/ bullseye main
        
        Add this line for Sid: deb https://notesalexp.org/tesseract-ocr-dev/sid/ sid main
        
        2.2. Ubuntu
        
        Add this line for Xenial: deb https://notesalexp.org/tesseract-ocr-dev/xenial/ xenial main

        Add this line for Bionic: deb https://notesalexp.org/tesseract-ocr-dev/bionic/ bionic main
        
        Add this line for Cosmic: deb https://notesalexp.org/tesseract-ocr-dev/cosmic/ cosmic main

        Add this line for Disco: deb https://notesalexp.org/tesseract-ocr-dev/disco/ disco main
        
        2.2. Raspbian
        
        Add this line for Stretch: deb https://notesalexp.org/tesseract-ocr-dev/raspbian/stretch/ stretch main
        
        Add this line for Buster: deb https://notesalexp.org/tesseract-ocr-dev/raspbian/buster/ buster main
        
        Save and close sources.list
        
        3.Fetch and install the GnuPG key
        
        sudo apt-get update -oAcquire::AllowInsecureRepositories=true
        
        sudo apt-get install notesalexp-keyring -oAcquire::AllowInsecureRepositories=true
        
        sudo apt-get update
        
        or
       
        wget -O - https://notesalexp.org/debian/alexp_key.asc | sudo apt-key add -

        sudo apt-get update
        
        4. Enjoy
 
        sudo apt-get install tesseract-ocr



2. wget https://github.com/tesseract-ocr/tessdata/raw/master/eng.traineddata

3. mv eng.traineddata /usr/local/share/tessdata/


