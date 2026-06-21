import subprocess
import statistics


TARGETS = ["1.1.1.1", "8.8.8.8", "9.9.9.9"]


def ping(interface, target, count=3):
    cmd = ["ping", "-I", interface, "-c", str(count), "-W", "1", target]

    try:
        out = subprocess.check_output(cmd, text=True)
    except subprocess.CalledProcessError:
        return None

    # extrai tempo médio
    times = []

    for line in out.splitlines():
        if "time=" in line:
            try:
                t = float(line.split("time=")[1].split()[0])
                times.append(t)
            except:
                pass

    if not times:
        return None

    return statistics.mean(times)
