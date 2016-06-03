# Part of NHClinical. See LICENSE file for full copyright and licensing details
# -*- coding: utf-8 -*-
from openerp.tests.common import SingleTransactionCase


class TestStaffReallocationReallocate(SingleTransactionCase):

    EXPECTED_WARDS = [128, 256, 512, 1024]
    resp_calls = []

    @classmethod
    def setUpClass(cls):
        super(TestStaffReallocationReallocate, cls).setUpClass()
        cr, uid = cls.cr, cls.uid
        cls.activity_pool = cls.registry('nh.activity')
        cls.allocation_pool = cls.registry('nh.clinical.staff.reallocation')
        cls.allocating_pool = cls.registry('nh.clinical.allocating')
        cls.users_pool = cls.registry('res.users')
        cls.location_pool = cls.registry('nh.clinical.location')
        cls.nurse = cls.users_pool.create(cr, uid, {
            'name': 'Nurse 1',
            'login': 'complete_test_nurse1'
        })
        cls.hca = cls.users_pool.create(cr, uid, {
            'name': 'HCA 1',
            'login': 'complete_test_hca1'
        })
        cls.location = cls.location_pool.create(cr, uid, {
            'usage': 'bed', 'name': 'Loc3',
            'type': 'poc', 'parent_id': 1})
        cls.ward_location = cls.location_pool.create(cr, uid, {
            'usage': 'ward', 'name': 'Loc4',
            'type': 'poc', 'parent_id': 1})
        cls.allocation = cls.allocating_pool.create(cr, uid, {
            'nurse_id': cls.nurse,
            'hca_ids': [cls.hca],
            'location_id': cls.location
        })

    def setUp(self):
        cr, uid = self.cr, self.uid
        super(TestStaffReallocationReallocate, self).setUp()

        def mock_get_default_allocatings(*args, **kwargs):
            context = kwargs.get('context')
            return [1]
        
        def mock_reallocation_wizard_read(*args, **kwargs):
            context = kwargs.get('context')
            return {
                'location_ids': [1, 2, 3, 4],
                'user_ids': [1, 2]
            }
        
        def mock_user_read(*args, **kwargs):
            context = kwargs.get('context')
            return {
                'location_ids': [1, 2, 3, 4]
            }
        
        def mock_responsibility_allocation_activity(*args, **kwargs):
            context = kwargs.get('context')
            if context and context.get('test') == 'calls_methods':
                global resp_allo_act_called
                resp_allo_act_called = True
            return True
        
        def mock_user_patient_unfollow(*args, **kwargs):
            context = kwargs.get('context')
            if context and context.get('test') == 'calls_methods':
                global unfollow_called
                unfollow_called = True
            return True
        
        def mock_reallocation_write(*args, **kwargs):
            context = kwargs.get('context')
            return True

        self.allocation_pool._patch_method('_get_default_allocatings',
                                           mock_get_default_allocatings)
        self.allocation_pool._patch_method('read', 
                                           mock_reallocation_wizard_read)
        self.users_pool._patch_method('read', mock_user_read)
        self.allocation_pool._patch_method(
            'responsibility_allocation_activity', 
            mock_responsibility_allocation_activity)
        self.allocation_pool._patch_method('unfollow_patients_in_locations',
                                           mock_user_patient_unfollow)
        self.allocation_pool._patch_method('write', mock_reallocation_write)

    def tearDown(self):
        super(TestStaffReallocationReallocate, self).tearDown()
        self.allocation_pool._revert_method('read')
        self.allocation_pool._revert_method('_get_default_allocatings')
        self.users_pool._revert_method('read')
        self.allocation_pool._revert_method(
            'responsibility_allocation_activity')
        self.allocation_pool._revert_method('unfollow_patients_in_locations')
        self.allocation_pool._revert_method('write')

    def test_calls_reallocation(self):
        """
        Test that the calls the responsibility allocation method with the user
        ID and location IDS
        """
        self.allocation_pool.reallocate(self.cr, self.uid, [64],
                                        context={'test': 'calls_methods'})
        self.assertTrue(resp_allo_act_called)
        self.assertTrue(unfollow_called)
