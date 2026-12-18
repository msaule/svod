"""Run from the repository root with R and Pandoc on PATH. Does not stage changes in the user's index."""
import hashlib, os, subprocess, sys, tempfile, shutil
from pathlib import Path

def run(*args, env=None, cwd=None, capture=False):
    print('+', *args, flush=True)
    result=subprocess.run(args, env=env, cwd=cwd, check=True,
        stdout=subprocess.PIPE if capture else None)
    if capture: return result.stdout.decode().strip()

def hashes(folder):
    return {p.relative_to(folder).as_posix():hashlib.sha256(p.read_bytes()).hexdigest()
            for p in folder.rglob('*') if p.is_file()}

if __name__=='__main__':
    if not __debug__: raise RuntimeError('Enable assertions')
    env=dict(os.environ, RENV_CONFIG_AUTOLOADER_ENABLED='FALSE',
             _R_CHECK_CRAN_INCOMING_REMOTE_='false', _R_CHECK_CRAN_INCOMING_='false')
    with tempfile.TemporaryDirectory(prefix='svod-check-') as td:
        repo=Path(td)/'src'
        repo.mkdir()
        scratch=Path(td)/'scratch.git'
        run('git','init','--bare',str(scratch),env=env)
        gitenv=dict(env,GIT_DIR=str(scratch), GIT_WORK_TREE=str(Path.cwd()),
                    GIT_INDEX_FILE=str(Path(td)/'scratch-index'))
        selected=['.gitattributes','.gitignore','catalog','curation','docs-src','fixtures','pkg','qa','schemas']
        run('git','add','--',*selected,env=gitenv)
        tree=run('git','write-tree',env=gitenv,capture=True)
        print('Source tree',tree,flush=True)
        run('git','checkout-index','-a','--prefix='+repo.as_posix()+'/',env=gitenv)
        assert not (repo/'release-staging').exists()
        os.chdir(repo)
        lib=str(Path(td)/'locked')
        r=['Rscript','--vanilla']
        run(*r,'qa/isolate.R',lib,env=env)
        locked=dict(env,R_LIBS=lib,R_LIBS_SITE=lib,R_LIBS_USER=lib)
        run(*r,'curation/check.R',env=locked)
        for tag in ('verified_a','verified_b'):
            run(*r,'curation/run.R',tag,env=locked)
        pair=['release-staging/verified_a','release-staging/verified_b']
        run(*r,'curation/verify.R',*pair,env=locked)
        run(sys.executable,'curation/verify.py',*pair,env=env)
        fixture=Path('pkg/svod/inst/extdata/example')
        assert hashes(fixture)==hashes(Path(pair[0])), 'Checked-in fixture diverges from clean build'
        before=hashes(Path('pkg/svod'))
        run(*r,'-e','roxygen2::roxygenise("pkg/svod",load_code=roxygen2::load_source)',env=env)
        after=hashes(Path('pkg/svod'))
        changed=[k for k in set(before)|set(after) if before.get(k)!=after.get(k)]
        assert not changed,changed
        run('R','CMD','build','pkg/svod',env=env)
        run(sys.executable,'curation/archive.py',env=env)
        install=Path(td)/'install'
        install.mkdir()
        run('R','CMD','INSTALL','--library='+str(install),'svod_0.1.2.tar.gz',env=locked)
        smoke=Path(td)/'smoke.R'
        shutil.copyfile('pkg/svod/tests/smoke.R',smoke)
        run(*r,smoke.name,cwd=td,env=dict(locked,R_LIBS=str(install)+os.pathsep+lib))
        print('PASS clean checkout, two builds, fixture parity, regenerated documentation, archive and external smoke test')
        os.chdir(Path(td).parent)
