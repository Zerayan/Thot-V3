from declaration import *

print(Res_Marque_Comp)


ls_Marque_Nom = [x[1] for x in Res_Marque_Comp]
ls_Marques_Ids = [x[0] for x in Res_Marque_Comp]

print(ls_Marque_Nom)
print(ls_Marques_Ids)

Marque = ["Kaeser", "Hydrovanne", "Inconnue"]
Marques_Ids = []
for marque in Marque:
    Marques_Ids.append([x[0] for x in Res_Marque_Comp][[x[1] for x in Res_Marque_Comp].index(marque)])

# Create a dictionary for fast lookups
marque_to_id = {x[1]: x[0] for x in Res_Marque_Comp}

# Map Marque names to their IDs
Marques_Ids = [marque_to_id.get(marque, None) for marque in Marque]



print(Marques_Ids)