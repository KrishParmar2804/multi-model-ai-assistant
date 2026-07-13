from tkinter import *
import requests

def prompt():
    user_input = Generate_Request.get()
    response = requests.post('http://127.0.0.1:8000/chat', json={"prompt": user_input})
    print(response.status_code)
    data = response.json()
    
    Response.delete(1.0, END)
    if data["type"] == "text":
        Response.insert(1.0, data["content"])
    else:
        Response.insert(1.0, f"Image Ready!")

application = Tk()
application.title("Llama 3.1 Generator")
application.geometry("500x400")

Generate_Request = Entry(application, width=50)
Generate_Request.pack(pady=10)
Generate_Request.bind("<Return>", lambda event: prompt())

Submit_Button = Button(application, text="Send", command=prompt)
Submit_Button.pack(pady=5)

Response = Text(application, height=15, width=60)
Response.pack(pady=10)

application.mainloop()