from log import logger

class InputProvider:
    def get_input(self, prompt: str) -> str:
        return input(prompt)

class Saisie:
    def __init__(self, provider=None):
        self.provider = provider or InputProvider()
        self.oui = {'oui', 'o', 1, ''}
        self.non = {'non', 'n', 0}

    def Defaut(self, question: str, defaut: str) -> str:
        """
        Demande la saisie d'une valeur avec une valeur par défaut proposée si rien n'est saisi.
        Retourne une string.
        quesiton = question posée sans le double point et l'espace
        defaut = valeur par défaut si rien n'est saisi
        """
        logger.debug(f"Saisie de {question} avec valeur par défaut {defaut}")
        return self.provider.get_input(f"{question} (Par défaut : {defaut}) : ") or defaut

    def Entier(self, question: str, defaut: int = 0) -> int:
        """
        Demande la saisie d'une valeur avec une valeur par défaut proposée si rien n'est saisi.
        Retourne un int.
        question = question posée sans le double point et l'espace
        defaut = valeur par défaut si rien n'est saisi, doit etre un int
        """
        # Demande la saisie d'une valeur avec une valeur par défaut proposée si rien n'est saisi. Retourne un int.
        while True:
            var = self.provider.get_input(f"{question} (Par défaut : {defaut}) : ")
            if var == "":
                logger.debug(f"Saisie de {question} avec valeur par défaut {defaut}")
                return defaut
            try:
                var = int(var)
                logger.info(f"Saisie de {question} avec valeur {var}")
                return var
            except Exception:
                logger.debug(f"Erreur de saisie pour {question}, valeur entrée : {var}")
                print("Ce n'est pas un entier, recommencer ou Ctrl+C pour abandonner")

    def Nb(self, question: str, defaut: float = 0.0) -> float:
        """
        Demande la saisie d'une valeur avec une valeur par défaut proposée si rien n'est saisi.
        Retourne un float.
        question = question posée sans le double point et l'espace
        defaut = valeur par défaut si rien n'est saisi, doit etre un float
        """
        while True:
            var = self.provider.get_input(f"{question} (Par défaut : {defaut}) : ")
            if var == "":
                logger.debug(f"Saisie de {question} avec valeur par défaut {defaut}")
                return defaut
            try:
                var = float(var)
                logger.debug(f"Saisie de {question} avec valeur {var}")
                return var
            except Exception:
                print("Ce n'est pas un nombre, recommencer ou Ctrl+C pour abandonner")

    def Bool(self, question: str, defaut: str = "Oui") -> bool:
        """
        Demande la saisie d'une valeur booléenne avec une valeur par défaut proposée si rien n'est saisi.
        Retourne un booléen.
        quesiton = question posée sans le double point et l'espace
        defaut = valeur par défaut si rien n'est saisi, doit être "Oui" ou "Non"
        'oui', 'o', '' sont considérés comme des réponses positives  (True)
        'non', 'n' sont considérés comme des réponses négatives (False)
        les majuscules/minuscules n'ont pas d'importance
        """
        while True:
            ON = self.provider.get_input(f"{question} (Par défaut : {defaut}) : ")
            if ON.lower() in self.oui:
                logger.debug(f"Saisie de {question} avec valeur True")
                return True
            elif ON.lower() in self.non:
                logger.debug(f"Saisie de {question} avec valeur False")
                return False
            else:
                print("Réponse non reconnue, recommencer ou Ctrl+C pour abandonner")

