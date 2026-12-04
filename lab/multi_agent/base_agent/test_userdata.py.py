from userdata import UserData


userdata = UserData()

print("Estado inicial:")
print(userdata.summary())

# Atualização dos dados
userdata.name = "Carlos"
userdata.intent = "suporte"
userdata.status = "in_progress"

print("\nEstado atualizado:")
print(userdata.summary())