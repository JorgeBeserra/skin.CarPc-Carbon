"""Mensagens de energia do ESP32 (firmware build-623 ou mais novo).

O ESP32 controla o rele do Raspberry e do amplificador:
  ShutdownForInactivity  CAN parado ha 1 min: avisa na tela
  ShutdownCanceled       o CAN voltou antes do desligamento
  ShuttingDown           CAN parado ha 2 min: responder SHUTDOWN=1 e desligar o sistema.
                         O ESP32 corta o rele 25 s depois da resposta e religa quando
                         o CAN voltar.
Sem dependencias do Kodi, para poder ser testado fora dele.
"""

WARNING = "ShutdownForInactivity"
CANCELED = "ShutdownCanceled"
SHUTTING_DOWN = "ShuttingDown"
ACK_COMMAND = "SHUTDOWN=1"


class PowerEvents:
    def __init__(self, send, notify, power_down, log=lambda msg: None):
        self.send = send              # send(cmd) -> bool, escreve na serial do ESP32
        self.notify = notify          # notify(titulo, texto)
        self.power_down = power_down  # desliga o sistema
        self.log = log
        self.shutting_down = False

    def handle(self, line):
        """Retorna True se a linha era uma mensagem de energia."""
        if line == WARNING:
            if not self.shutting_down:
                self.notify("Carro desligado", "O sistema desliga em 1 minuto se o carro continuar parado.")
            return True
        if line == CANCELED:
            if not self.shutting_down:
                self.notify("Carro ligado", "Desligamento cancelado.")
            return True
        if line == SHUTTING_DOWN:
            # O ESP32 repete o pedido ate receber a resposta: responde sempre,
            # mas so desliga o sistema uma vez.
            sent = self.send(ACK_COMMAND)
            if not self.shutting_down:
                self.shutting_down = True
                self.log(f"Desligando o sistema a pedido do ESP32 (resposta enviada: {sent})")
                self.power_down()
            return True
        return False
