import signal
import sys
import time

from netmux.core.health import get_health
from netmux.sdwan.controller import reconcile


def print_report():
    report = get_health()

    print("\nNetMux - Link Health\n")

    for r in report:
        print(r["interface"])
        print(f"  latency: {r['latency']}")
        print(f"  score:   {r['score']}")
        print("-" * 30)


# -----------------------
# MODOS MANUAIS
# -----------------------


def once():
    print_report()
    try:
        reconcile()
    except Exception as e:
        print(f"\nErro ao reconciliar rotas: {e}", file=sys.stderr)
        print("Certifique-se de executar o netmux com privilégios de superusuário (sudo).", file=sys.stderr)
        sys.exit(1)


def watch():
    try:
        while True:
            print("\033c", end="")
            print_report()
            time.sleep(2)
    except KeyboardInterrupt:
        print("\nStopped.")


# -----------------------
# DAEMON (systemd)
# -----------------------

RUNNING = True


def handle_reload(_signum, _frame):
    print("NetMux: soft reload")
    try:
        reconcile()
    except Exception as e:
        print(f"Erro ao reconciliar durante o reload: {e}", file=sys.stderr)


def handle_stop(_signum, _frame):
    global RUNNING
    RUNNING = False


def daemon():
    print("NetMux daemon started")

    signal.signal(signal.SIGUSR1, handle_reload)
    signal.signal(signal.SIGTERM, handle_stop)
    signal.signal(signal.SIGINT, handle_stop)

    # Verifica permissões de root na inicialização
    try:
        import os
        if hasattr(os, "geteuid") and os.geteuid() != 0:
            print("Aviso: O daemon pode precisar de privilégios de root (sudo) para alterar rotas.", file=sys.stderr)
    except Exception:
        pass

    while RUNNING:
        try:
            reconcile()
        except Exception as e:
            print(f"Erro durante a reconciliação do daemon: {e}", file=sys.stderr)
        time.sleep(5)

    print("NetMux stopped")


# -----------------------
# ENTRYPOINT
# -----------------------


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "once"

    if mode == "once":
        once()
    elif mode == "watch":
        watch()
    elif mode == "daemon":
        daemon()
    else:
        print("Usage: netmux [once|watch|daemon]")
