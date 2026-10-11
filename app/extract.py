import pdfplumber

#print(pdfplumber.__version__)


   

#print(joining)


def extract_text(filepath):
 opening=pdfplumber.open(filepath)

 store=[]
 for page in opening.pages:
   Ext=page.extract_text()
   if Ext is None:
    store.append("")
   else:
    store.append(Ext)
 joining = "\n".join(store)   
 opening.close()
 return joining 
if __name__ == "__main__":
    print(extract_text("data/samples/Sample RESUME for project.pdf"))