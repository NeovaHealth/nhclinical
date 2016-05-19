# Part of NHClinical. See LICENSE file for full copyright and licensing details
# -*- coding: utf-8 -*-
from openerp.tests.common import SingleTransactionCase


class TestUserAllocationComplete(SingleTransactionCase):

    EXPECTED_WARDS = [128, 256, 512, 1024]

    @classmethod
    def setUpClass(cls):
        super(TestUserAllocationComplete, cls).setUpClass()
        cls.activity_pool = cls.registry('nh.activity')
        cls.allocation_pool = cls.registry('nh.clinical.staff.allocation')
        cls.allocating_pool = cls.registry('nh.clinical.allocating')

    def setUp(self):
        cr, uid = self.cr, self.uid
        super(TestUserAllocationComplete, self).setUp()

        def mock_allocation_wizard_browse(*args, **kwargs):
            context = kwargs.get('context')
            if context and 'complete_test' in context:
                return self.allocation_pool.new(cr, uid, {
                    'allocating_ids': [],
                    'user_ids': []
                })
            else:
                return mock_allocation_wizard_browse.origin(*args, **kwargs)

        def mock_allocating_browse(*args, **kwargs):
            return []

        self.allocation_pool._patch_method('browse',
                                           mock_allocation_wizard_browse)
        self.allocating_pool._patch_method('browse', mock_allocating_browse)

    def tearDown(self):
        super(TestUserAllocationComplete, self).tearDown()
        self.allocation_pool._revert_method('browse')
        self.allocating_pool._revert_method('browse')

    # def test_completes_users_from_locations(self):
    #     """
    #     Test that complete is deallocating the users from the correct
    #     locations
    #     """
    #     self.allocation_pool.complete(self.cr, self.uid, [64],
    #                                     context='complete_test_user_write')
    #     self.assertEqual(user_locations[0], 5)
    #     self.assertEqual(user_locations[1], location_ids)
    #
    # def test_adds_allocating_ids(self):
    #     """
    #     Make sure that complete is writing the correct
    #     allocation ids to the model and changing the stage to users
    #     """
    #     self.allocation_pool.complete(
    #         self.cr, self.uid, [64],
    #         context='complete_test_allocation_write')
    #     self.assertEqual(allocating_ids['allocating_ids'],
    #                      [[6, 0, [1, 1]]])
    #     self.assertEqual(allocating_ids['stage'], 'users')
    #
    # def test_create_responsibility_allocation_activities(self):
    #     """
    #     Make sure that complete is creating and completing responsibility
    #     allocation activities for the allocation
    #     """
    #     self.allocation_pool.complete(
    #         self.cr, self.uid, [64],
    #         context='complete_test_resp_allocation')
    #     self.assertEqual(resp_allocation, [ward_id])
    #
    # def test_unfollow_patients_in_locations(self):
    #     """
    #     Make sure that complete is unfollowing all patients in the location
    #     so there's no followed patients persisting after a reallocation
    #     """
    #     self.allocation_pool.complete(
    #         self.cr, self.uid, [64],
    #         context='complete_test_unfollow')
    #     self.assertEqual(unfollow, location_ids)

    def test_returns_wizard_id(self):
        """
        Test that the submit_wards method returns the wizard ID to the frontend
        so it can be passed to the next part of the wizard
        """
        wizard_test = self.allocation_pool.complete(
            self.cr, self.uid, [64], context='complete_test')
        self.assertEqual(wizard_test, {'type': 'ir.actions.act_window_close'})

    def test_errors_on_bad_id(self):
        """
        Method should error when passed an ID that isn't an int
        """
        with self.assertRaises(ValueError) as id_error:
            self.allocation_pool.complete(
                self.cr, self.uid, 'this is a test',
                context='complete_test')
        self.assertEqual(id_error.exception.message,
                         'Invalid ID passed to complete')
