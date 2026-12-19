"""tools/city.py --site NAME transfer stages under NAME; Gideon keeps gideon and its paths."""
from pathlib import Path
import json,subprocess,sys,tempfile,unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import city

class Namespace(unittest.TestCase):
    def test_gideon_default(self):
        self.assertEqual(city.namespace(),'gideon')
        self.assertEqual(city.namespace(ROOT/'cities/gideon'),'gideon')

    def test_folder_name_and_plan_field(self):
        with tempfile.TemporaryDirectory() as tmp:
            site=Path(tmp)/'Fenward';site.mkdir()
            (site/'plan.json').write_text(json.dumps(dict(pins={})))
            self.assertEqual(city.namespace(site),'fenward')
            (site/'plan.json').write_text(json.dumps(dict(namespace='Fen-Ward')))
            self.assertEqual(city.namespace(site),'fen-ward')
            (site/'plan.json').write_text(json.dumps(dict(namespace='../up')))
            with self.assertRaises(SystemExit):city.namespace(site)

    def test_mesh_folder_matches_the_shell_spelling(self):
        # transfer.sh and project.sh spell the folder ${lower^} of the lower-case name, as pack.mesh_folder capitalizes.
        for name in ('gideon','fen-ward','Gideon'):
            shell=subprocess.run(['bash','-c','lower=${1,,};echo Argonia/${lower^}','-',name],capture_output=True,text=True).stdout.strip()
            self.assertEqual(shell,'Argonia/'+name.capitalize())
        self.assertEqual('gideon'.capitalize(),'Gideon')

    def test_scripts_pass_it_on(self):
        transfer=(ROOT/'targets/skyrim-se/transfer.sh').read_text()
        project=(ROOT/'targets/skyrim-argonia/project.sh').read_text()
        for text in (transfer,project):
            self.assertIn('export SITE_NAMESPACE=${SITE_NAMESPACE:-gideon}',text)
            self.assertNotIn("anchor('gideon')",text)
            self.assertIn('--namespace "$SITE_NAMESPACE"',text)
            self.assertIn('stage.anchor(sys.argv[1])',text)
        self.assertIn("SITE_NAMESPACE=namespace()",(ROOT/'tools/city.py').read_text())
        for script in ('targets/skyrim-se/transfer.sh','targets/skyrim-argonia/project.sh'):
            self.assertEqual(subprocess.run(['bash','-n',str(ROOT/script)]).returncode,0,script)

    def test_pack_and_publish_take_it_from_the_environment(self):
        for script in ('targets/skyrim-se/pack.py','targets/skyrim-se/publish.py'):
            self.assertIn("'--namespace',default=os.environ.get('SITE_NAMESPACE','gideon')",(ROOT/script).read_text(),script)

    def test_transfer_stages_under_the_name(self):
        # The stand-in interpreter of test_pack.Transfer: record each call with the namespace it saw.
        import os
        for env,folder in (({},'Gideon'),({'SITE_NAMESPACE':'fenward'},'Fenward')):
            with tempfile.TemporaryDirectory() as temp:
                work=Path(temp)/'city';tools=Path(temp)/'bin';log=Path(temp)/'log'
                for f in (work/'Data/textures',work/'src',tools,Path(temp)/'scratch'):f.mkdir(parents=True)
                (tools/'python').write_text('#!/bin/bash\necho "$SITE_NAMESPACE $@" >> "$LOG"\n'
                    'case "$1" in -c) echo 7 9;; src/pack.py) mkdir -p "$2/Data/meshes";; src/export.py) mkdir -p "$MESH_OUT";; esac\n')
                (tools/'python').chmod(0o755)
                (work/'src/project.sh').write_text('echo "Project variant in /nowhere"; echo "project $SITE_NAMESPACE" >> "$LOG"\n')
                subprocess.run(['bash',str(ROOT/'targets/skyrim-se/transfer.sh')],cwd=work,check=True,capture_output=True,
                               env=dict(os.environ,PATH=f'{tools}:{os.environ["PATH"]}',LOG=str(log),**env))
                lines=log.read_text().splitlines();name=folder.lower()
                self.assertTrue(all(l.split()[0]==name for l in lines if not l.startswith('project ')),lines)
                self.assertIn(f'project {name}',lines)
                self.assertTrue(any(l.endswith(f'/Data/meshes/Argonia/{folder}') and ' src/pack.py ' in l for l in lines),lines)
                self.assertIn(f'{name} src/export.py --namespace {name}',lines)
                self.assertTrue(any(f'stage.anchor(sys.argv[1])[:2])' in l and l.endswith(' '+name) for l in lines),lines)

if __name__=='__main__':unittest.main()
