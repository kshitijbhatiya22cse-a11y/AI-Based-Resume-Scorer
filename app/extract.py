import pdfplumber
#os was imported to use os.path.exist function,to check whether the file i.e. uploaded resume exist in the first place.
import os
#the down comment is just to check if pdfplumber has been succesfully imported.
#print(pdfplumber.__version__)


#The function is created to accept file and make pdf into readable text 
def extract_text(filepath):
 
 #checking if the file exist
 if not os.path.exists(filepath):
   raise FileNotFoundError("File cannot be found")
 
 #Checking if the file is in pdf format
 checking_format=filepath.lower().endswith('.pdf')
 if not checking_format:
   raise ValueError("Incorrect file format")
 
 opening=pdfplumber.open(filepath)

#The list down below store the content of file/resume in text string format
 store=[]
#The loop if the file has multiple pages
 for page in opening.pages:
   Ext=page.extract_text(x_tolerance=2)
   if Ext is None:
    store.append("")
   else:
    store.append(Ext)
 joining = "\n".join(store)   
 opening.close()
 return joining 


if __name__ == "__main__":
    print(extract_text("data/samples/Sample RESUME for project.pdf"))
  
  # The comment down print is used to check if the error handling works or not for invaild file format ,i.e anything aside from pdf. Error handlilng was handled several code above with the message raised invalid file format. 
  # print(extract_text("README.md"))


def clean_text():
 pass