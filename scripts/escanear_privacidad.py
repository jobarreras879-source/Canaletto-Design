# -*- coding: utf-8 -*-
"""Busca en el repositorio datos que no deben publicarse: credenciales, correos, rutas locales y archivos privados.

    python scripts/escanear_privacidad.py            # revisa el árbol de trabajo
    python scripts/escanear_privacidad.py --historial  # además, todo el historial de git

Patrones genéricos (no contiene nombres de clientes: esa lista vive solo en el equipo del autor, en el
script que arma este repositorio). Sale con código 1 si encuentra algo.

Si aparece un secreto en el historial: revócalo primero en el servicio que lo emitió y después pide
autorización para reescribir el historial. Este script no reescribe nada.
"""
import os
import re
import subprocess
import sys

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
TEXTO = {'.md', '.py', '.js', '.json', '.txt', '.html', '.css', '.yml', '.yaml', '.csv', '.ejemplo', '.example', ''}
PATRONES = [
    ('llave de API', re.compile(r'(sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|AKIA[0-9A-Z]{16}|'
                                r'AIza[0-9A-Za-z_-]{35}|xox[abp]-[A-Za-z0-9-]{10,})')),
    ('asignación de secreto', re.compile(r'(?i)\b(api[_-]?key|secret|password|passwd|token)\s*[:=]\s*["\'][^"\'\s]{8,}["\']')),
    ('llave privada', re.compile(r'-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----')),
    ('correo', re.compile(r'[A-Za-z0-9._%+-]+@(?!(?:ejemplo\.com|example\.com|users\.noreply\.github\.com|anthropic\.com|github\.com)\b)'
                          r'[A-Za-z0-9-]+\.[A-Za-z.]{2,}')),
    ('ruta local de usuario', re.compile(r'(?i)[A-Z]:\\+Users\\+[A-Za-z]|/home/[a-z][a-z0-9_-]+/|/Users/[A-Za-z][A-Za-z0-9_-]+/')),
]
# carpetas de terceros que se copian tal cual (sus ejemplos traen direcciones de documentación)
OMITIR = ('skills/reportes-plataforma/diseno/', '.git/')
PERMITIDOS = ('git@github.com', 'noreply@anthropic.com')
ARCHIVOS_PRIVADOS = re.compile(r'(^|/)(\.env|credentials\.json|.*\.pem|.*\.key|id_rsa.*)$')


def revisar_texto(rel, texto):
    malos = []
    for nombre, pat in PATRONES:
        for m in pat.finditer(texto):
            frag = m.group(0)
            if any(p in texto[max(0, m.start() - 40):m.end() + 40] for p in PERMITIDOS) and nombre == 'correo':
                continue
            linea = texto.count('\n', 0, m.start()) + 1
            malos.append('%s:%d  %s  "%s"' % (rel, linea, nombre, frag[:40]))
    return malos


def arbol():
    malos = []
    for raiz, dirs, archivos in os.walk(RAIZ):
        rel_dir = os.path.relpath(raiz, RAIZ).replace('\\', '/')
        if rel_dir.startswith('.git') or any((rel_dir + '/').startswith(o) for o in OMITIR):
            dirs[:] = []
            continue
        for a in archivos:
            rel = (rel_dir + '/' + a).lstrip('./') if rel_dir != '.' else a
            if ARCHIVOS_PRIVADOS.search(rel) and not rel.endswith('.env.example'):
                malos.append('%s  archivo privado' % rel)
            ext = os.path.splitext(a)[1].lower()
            if ext not in TEXTO or rel.endswith('escanear_privacidad.py'):
                continue
            try:
                with open(os.path.join(raiz, a), encoding='utf-8', errors='replace') as f:
                    malos += revisar_texto(rel, f.read())
            except OSError:
                pass
    return malos


def historial():
    r = subprocess.run(['git', '-C', RAIZ, 'log', '-p', '--all', '--no-color'], capture_output=True, text=True,
                       encoding='utf-8', errors='replace')
    if r.returncode != 0:
        return ['git log falló: ' + r.stderr[:200]]
    por_archivo, actual = {}, None
    for linea in r.stdout.split('\n'):                 # líneas agregadas, agrupadas por el archivo del diff
        if linea.startswith('+++ '):
            actual = linea[6:] if linea.startswith('+++ b/') else None
        elif linea.startswith('+') and actual:
            por_archivo.setdefault(actual, []).append(linea[1:])
    malos = []
    for archivo, lineas in sorted(por_archivo.items()):
        if any(archivo.startswith(o) for o in OMITIR) or archivo.endswith('escanear_privacidad.py'):
            continue
        malos += ['historial: ' + m for m in revisar_texto(archivo, '\n'.join(lineas))]
    return malos


def main():
    if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
        try:
            sys.stdout.reconfigure(encoding='utf-8')
        except Exception:
            pass
    malos = arbol()
    if '--historial' in sys.argv:
        malos += historial()
    if malos:
        print('Posibles datos privados (%d):' % len(malos))
        for m in malos[:100]:
            print('  ' + m)
        sys.exit(1)
    print('Privacidad: sin credenciales, correos personales, rutas locales ni archivos privados.')


if __name__ == '__main__':
    main()
