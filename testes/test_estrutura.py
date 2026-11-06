import unittest
from contextlib import redirect_stdout
from io import StringIO

from de_ni.principal import main


class TesteEstrutura(unittest.TestCase):

    def test_execucao_principal(self):
        saida = StringIO()

        with redirect_stdout(saida):
            main()

        self.assertEqual(
            saida.getvalue().strip(),
            "DE-NI: estrutura inicial funcionando."
        )


if __name__ == "__main__":
    unittest.main()
