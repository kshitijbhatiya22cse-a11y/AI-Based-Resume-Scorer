import pdfplumber

#print(pdfplumber.__version__)
opening=pdfplumber.open("data/samples/Sample RESUME for project.pdf")

store=[]

for page in opening.pages:
  Ext=page.extract_text()
  if Ext is None:
   store.append("")
  else:
   store.append(Ext)
   
joining = "\n".join(store)   
print(joining)
opening.close()