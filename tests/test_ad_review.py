from igris.ad_review import assess, export

def test_review(tmp_path):
    p=tmp_path/'input.txt'; p.write_text('RequireSecuritySignature : False\nLDAPServerIntegrity : 2')
    r=assess([p]); assert [f['status'] for f in r['findings']]==['Fail','Pass','Not Assessed']
    export(r,tmp_path/'out'); assert len(list((tmp_path/'out').iterdir()))==5

def test_conflict(tmp_path):
    p=tmp_path/'input.txt'; p.write_text('RequireSecuritySignature : False\nRequireSecuritySignature : True')
    assert assess([p])['findings'][0]['status']=='Not Assessed'
