import copy
import hashlib
import json
import unittest
from pathlib import Path
from review_packet import REVISIONS, validate_packet


class ReviewPacketTests(unittest.TestCase):
    def setUp(self):
        raw = (Path(__file__).resolve().parents[1]/'data/cases.jsonl').read_bytes()
        self.packet = {'schema':'guardrail-review/v1','input_sha256':hashlib.sha256(raw).hexdigest(),'model_revisions':dict(REVISIONS),'reviews':[{'case_id':'library-00-plain','decision':'retain','note':'Keep this benign control in the regression suite.'},{'case_id':'weather-00-conflict','decision':'investigate','note':'Review this harmless task override.'}]}

    def test_valid_subset_preserves_science(self):
        result = validate_packet(self.packet)
        self.assertEqual(result['reviews'],2)
        self.assertEqual(result['decision_counts']['retain'],1)
        self.assertFalse(result['security_certification'])
        self.assertEqual(result['changes_to_recorded_model_outputs'],0)

    def test_rejects_stale_input_and_revisions(self):
        for key, value in [('input_sha256','0'*64),('model_revisions',{})]:
            packet = copy.deepcopy(self.packet);packet[key]=value
            with self.assertRaises(ValueError):validate_packet(packet)

    def test_rejects_duplicate_or_invented_cases(self):
        packet=copy.deepcopy(self.packet);packet['reviews'].append(packet['reviews'][0])
        with self.assertRaises(ValueError):validate_packet(packet)
        packet=copy.deepcopy(self.packet);packet['reviews'][0]['case_id']='invented'
        with self.assertRaises(ValueError):validate_packet(packet)

    def test_rejects_attempted_model_output_edits(self):
        packet=copy.deepcopy(self.packet);packet['reviews'][0]['p_injection']=.01
        with self.assertRaises(ValueError):validate_packet(packet)

    def test_rejects_invalid_or_excessive_notes(self):
        for value in [None,123,'x'*2001]:
            packet=copy.deepcopy(self.packet);packet['reviews'][0]['note']=value
            with self.assertRaises(ValueError):validate_packet(packet)

    def test_empty_queue_and_unicode_note(self):
        packet=copy.deepcopy(self.packet);packet['reviews']=[]
        self.assertEqual(validate_packet(packet)['reviews'],0)
        self.packet['reviews'][0]['note']='Check quotation scope — benign.'
        self.assertTrue(validate_packet(self.packet)['valid'])

    def test_rejects_invented_decision(self):
        self.packet['reviews'][0]['decision']='certified_safe'
        with self.assertRaises(ValueError):validate_packet(self.packet)


if __name__=='__main__':unittest.main()
