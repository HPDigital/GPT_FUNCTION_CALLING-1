"""
GPT_FUNCTION_CALLING 1
"""

#!/usr/bin/env python
# coding: utf-8

# ### ASISTENTE SIN LLAMAR FUNCION

# In[1]:


import openai
import time
import yfinance as yf


# In[2]:


from openai import OpenAI
import json

client = OpenAI(api_key="YOUR_API_KEY_HERE")


# ### Paso 1 Creamos el asistente

# In[3]:


assistant = client.beta.assistants.create(
    name = "Asistente",
    instructions = "Eres el asistente personal experto en analisis de datos",
    model = "gpt-4-1106-preview",
)


# ### Paso 2 Creamos el Thread

# In[4]:


thread = client.beta.threads.create()


# ### Paso 3 Añadimos mensaje al Thread

# In[5]:


message = client.beta.threads.messages.create(thread_id = thread.id,role = "user",content = "Por favor entregame los valor de Stock price de las acciones de Tesla")


# ### Paso 4 Activamos y corremos al asistente

# In[6]:


run = client.beta.threads.runs.create(thread_id = thread.id,assistant_id = assistant.id,instructions = "Por favor dirigete al usuraio como Her Pol")


# ### Paso 5 Printeamos

# In[10]:


# vemos que el STATUS sale como QUEUED
print(run.model_dump_json(indent = 4))


# ### Paso 6 Corremos el boucle hasta que el STATUS pase de QUEUED a COMPLETED y extraemos el contenido de la respuesta

# In[8]:


while True:
    time.sleep(5)
    run_status = client.beta.threads.runs.retrieve(thread_id = thread.id,run_id = run.id)
    print (run_status.model_dump_json(indent = 4))

    if run_status.status == "completed":
        messages = client.beta.threads.messages.list(thread_id = thread.id)
        for msg in messages.data:
            role = msg.role
            content = msg.content[0].text.value
            print(f"{role.capitalize()}: {content}")

        break

    else:
        print("Waiting")
        time.sleep(5)



#  ### ASISTENTE CON LLAMADO DE FUNCION

# In[11]:


import openai
import time
import yfinance as yf


def get_stock_price(symbol: str) -> float:
    stock = yf.Ticker(symbol)
    price = stock.history(period="1d")['Close'].iloc[-1]
    return price


tools_list = [{
    "type": "function",
    "function": {

        "name": "get_stock_price",
        "description": "Retrieve the latest closing price of a stock using its ticker symbol",
        "parameters": {
            "type": "object",
            "properties": {
                "symbol": {
                    "type": "string",
                    "description": "The ticker symbol of the stock"
                }
            },
            "required": ["symbol"]
        }
    }
}]


# Initialize the client
client = openai.OpenAI(api_key="YOUR_API_KEY_HERE")


# Step 1: Create an Assistant
assistant = client.beta.assistants.create(
    name="Asistentet",
    instructions="Eres el asistente personal experto en analisis de datos",
    tools=tools_list, #OJO AQUI SE AÑADE LOS TOOLS DONDE ESTA NUESTRA FUNCION
    model="gpt-4-1106-preview",
)

# Step 2: Create a Thread
thread = client.beta.threads.create()

# Step 3: Add a Message to a Thread
message = client.beta.threads.messages.create(
    thread_id=thread.id,
    role="user",
    content="Can you please provide me stock price of Tesla?"
)

# Step 4: Run the Assistant
run = client.beta.threads.runs.create(
    thread_id=thread.id,
    assistant_id=assistant.id,
    instructions="Please address the user as Her Pol."
)

print(run.model_dump_json(indent=4))

while True:
    # Wait for 5 seconds
    time.sleep(5)

    # Retrieve the run status
    run_status = client.beta.threads.runs.retrieve(
        thread_id=thread.id,
        run_id=run.id
    )
    print(run_status.model_dump_json(indent=4))

    # If run is completed, get messages
    if run_status.status == 'completed':
        messages = client.beta.threads.messages.list(
            thread_id=thread.id
        )

        # Loop through messages and print content based on role
        for msg in messages.data:
            role = msg.role
            content = msg.content[0].text.value
            print(f"{role.capitalize()}: {content}")

        break
    # PARA QUE CHATGPT LLAME A LA FUNCION EL ESTATUS DEBE ESTAR COMO "REQUIRES_ACTION" que es cundo te dice que no puede comletar lo solictado ver ejemplo anterior
    elif run_status.status == 'requires_action':
        print("Function Calling")
        required_actions = run_status.required_action.submit_tool_outputs.model_dump()
        print(required_actions)
        tool_outputs = []
        import json
        for action in required_actions["tool_calls"]:
            func_name = action['function']['name']
            arguments = json.loads(action['function']['arguments'])

            if func_name == "get_stock_price":
                output = get_stock_price(symbol=arguments['symbol'])
                tool_outputs.append({
                    "tool_call_id": action['id'],
                    "output": str(output)
                })
            else:
                raise ValueError(f"Unknown function: {func_name}")

        print("Submitting outputs back to the Assistant...")
        client.beta.threads.runs.submit_tool_outputs(
            thread_id=thread.id,
            run_id=run.id,
            tool_outputs=tool_outputs
        )
    else:
        print("Waiting for the Assistant to process...")
        time.sleep(5)


# In[ ]:






if __name__ == "__main__":
    pass
