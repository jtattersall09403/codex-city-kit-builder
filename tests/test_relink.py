"""Exercise metadata-only relinking on isolated web and game copies."""
from copy import deepcopy
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
for part in ('kits/core','kits/blackwood','cities/gideon'):
    sys.path.insert(0,str(ROOT/part))
try:
    import relink
    import roomset
finally:
    del sys.path[:3]


def write(path,value):
    path.parent.mkdir(exist_ok=True,parents=True)
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')


class Links(unittest.TestCase):
    def setUp(self):
        folder=tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        root=Path(folder.name)
        self.old=root/'one.json'
        self.new=root/'two.json'
        self.survey=root/'interiors.json'
        self.web=root/'rooms'
        self.game=root/'game'
        extra=['Stair',0,0,0,0,'Court',1,1,1]
        self.source=dict(layout=[['Leaf',4,9,3,.5,'Court',1,1,1.2],
                                 ['Casement',5,12,4,.51,'Wing',1,1,1.2],
                                 ['Hatch',9,4,0,.35,'Boat',1,1,1],extra])
        self.replacement=dict(layout=[extra,*deepcopy(self.source['layout'][:-1])])
        write(self.old,self.source)
        write(self.new,self.replacement)
        self.index={}
        for name,door,settings in [('Court','Leaf',dict(galleryHosts=['Wing'],matchExteriorScale=True,
                                                        parts=[['Casement',0,0,2,0]])),
                                   ('Boat','Hatch',{})]:
            room=dict(exterior=name,shell=name,door=door,name=name,transform=[1,0,3,.4],**settings)
            room.update(roomset.exterior(self.source,room))
            self.index[name]=dict(room,brief=name,revision='preserved',lights=[{'test':'Éclairage'}])
        self.install_survey(self.source)
        self.files={}
        for parent in (self.web,self.game):
            write(parent/'index.json',self.index)
            for name,r in self.index.items():
                write(parent/name/'room.json',r)
                write(parent/name/'Review/First/pass.json',{'image':'old','revision':r['revision']})
            for path in parent.rglob('*.json'):
                self.files[path]=path.read_bytes()
                os.link(path,path.with_suffix('.snapshot'))

    def install_survey(self,source):
        briefs={}
        destinations={}
        for name,r in self.index.items():
            e=roomset.exterior(source,r)
            trial=dict(r,**e)
            destinations[name]=e['slot']
            access=[]
            for item in [e,*e['galleries']]:
                n=item['exteriorOrdinal']
                row=source['layout'][n]
                access.append(dict(slot=item['slot'],ordinal=n,pose=row[1:5],role=relink.ROLES[row[0]],
                                   piece=row[0],primarySlot=e['slot']))
            briefs[name]=dict(access=access,entrySlot=e['slot'],trial=trial)
        write(self.survey,dict(briefs=briefs,loadDestinations=destinations))

    def run_links(self,apply=True):
        return relink.relink(self.old,self.new,self.survey,self.web,self.game,apply)

    def unchanged(self):
        for path,raw in self.files.items():
            self.assertEqual(path.read_bytes(),raw)
            self.assertTrue(path.samefile(path.with_suffix('.snapshot')))

    def test_hardlinks_and_ordinal_only_update(self):
        check=self.run_links(False)
        self.assertEqual(check,dict(rooms=2,galleries=1,changedLinks=3,changedFiles=6,written=0))
        self.unchanged()
        self.assertEqual(self.run_links()['written'],6)
        for path,raw in self.files.items():
            saved=path.with_suffix('.snapshot')
            self.assertEqual(raw,saved.read_bytes())
            if path.name=='pass.json':
                self.assertTrue(path.samefile(saved))
                self.assertEqual(raw,path.read_bytes())
            else:
                self.assertFalse(path.samefile(saved))
                pattern=rb'"exteriorOrdinal": [0-9]+'
                self.assertEqual(re.sub(pattern,b'',raw),re.sub(pattern,b'',path.read_bytes()))
        for parent in (self.web,self.game):
            index=json.loads((parent/'index.json').read_text())
            self.assertEqual(index['Court']['exteriorOrdinal'],1)
            self.assertEqual(index['Court']['galleries'][0]['exteriorOrdinal'],2)
            self.assertEqual(index['Boat']['exteriorOrdinal'],3)
            for name,r in index.items():
                self.assertEqual(json.loads((parent/name/'room.json').read_text()),r)
        self.assertEqual(self.run_links()['written'],0)

    def test_new_survey_and_web_only(self):
        self.install_survey(self.replacement)
        result=relink.relink(self.old,self.new,self.survey,self.web,apply=True)
        self.assertEqual(result['written'],3)
        self.assertEqual((self.game/'index.json').read_bytes(),self.files[self.game/'index.json'])

    def test_changed_door_gallery_pose_host_or_scale_blocks_every_write(self):
        for n,col,value in [(1,1,5),(1,8,1),(2,4,.52),(2,5,'Other'),(2,7,1.02),(3,8,1.01)]:
            with self.subTest(row=n,field=col):
                replacement=deepcopy(self.replacement)
                replacement['layout'][n][col]=value
                write(self.new,replacement)
                with self.assertRaises(ValueError):self.run_links()
                self.unchanged()
        replacement=deepcopy(self.replacement)
        replacement['layout'].append(replacement['layout'][2])
        write(self.new,replacement)
        with self.assertRaises(ValueError):self.run_links()
        self.unchanged()

    def test_inconsistent_survey_and_room_file(self):
        data=json.loads(self.survey.read_text())
        data['briefs']['Court']['access'][1]['ordinal']=2
        write(self.survey,data)
        with self.assertRaises(ValueError):self.run_links()
        self.unchanged()
        self.install_survey(self.source)
        last=self.game/'Boat/room.json'
        last.unlink()
        write(last,dict(self.index['Boat'],revision='different'))
        with self.assertRaises(ValueError):self.run_links()
        for path,raw in self.files.items():
            if path!=last:self.assertEqual(path.read_bytes(),raw)

    def test_write_failure_rolls_back_original_hardlinks(self):
        replace=os.replace
        def fail(source,target):
            if target==self.game/'index.json':raise OSError('simulated interruption')
            replace(source,target)
        with patch.object(relink.os,'replace',side_effect=fail):
            with self.assertRaisesRegex(OSError,'simulated interruption'):self.run_links()
        self.unchanged()
        for root in (self.game,self.web):
            self.assertFalse(list(root.rglob('.relink-*')))
