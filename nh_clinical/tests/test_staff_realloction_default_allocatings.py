from openerp.tests.common import SingleTransactionCase


class TestStaffReallocationDefaultAllocatings(SingleTransactionCase):

    BEDS = [1, 2, 3, 4, 5, 6, 7, 8, 9]

    @classmethod
    def setUpClass(cls):
        super(TestStaffReallocationDefaultAllocatings, cls).setUpClass()
        cr, uid = cls.cr, cls.uid
        cls.allocating_pool = cls.registry('nh.clinical.allocating')
        cls.users_pool = cls.registry('res.users')
        cls.groups_pool = cls.registry('res.groups')
        cls.location_pool = cls.registry('nh.clinical.location')
        cls.allocation_pool = cls.registry('nh.clinical.staff.reallocation')

        nurse_group = cls.groups_pool.search(
            cr, uid, [['name', '=', 'NH Clinical Nurse Group']])
        hca_group = cls.groups_pool.search(
            cr, uid, [['name', '=', 'NH Clinical HCA Group']])

        cls.nurse = cls.users_pool.create(cr, uid, {
            'name': 'Nurse 1',
            'groups_id': [[6, 0, nurse_group]],
            'login': 'complete_test_nurse1'
        })
        cls.hca = cls.users_pool.create(cr, uid, {
            'name': 'HCA 1',
            'groups_id': [[6, 0, hca_group]],
            'login': 'complete_test_hca1'
        })

        cls.bed = cls.location_pool.create(cr, uid, {
            'usage': 'bed',
            'name': 'Loc3',
            'type': 'poc',
            'parent_id': 1,
            'user_ids': [cls.nurse, cls.hca]
        })

        def mock_get_default_locations(*args, **kwargs):
            context = kwargs.get('context')
            if context and context == 'check_get_locations':
                global location_called
                location_called = True
            return [cls.bed]

        def mock_location_browse(*args, **kwargs):
            context = kwargs.get('context')
            if context and context == 'check_search':
                global sent_location_id
                sent_location_id = args[3]
            return mock_location_browse.origin(*args, **kwargs)

        cls.allocation_pool._patch_method('_get_default_locations',
                                          mock_get_default_locations)
        # cls.location_pool._patch_method('browse', mock_location_browse)

    @classmethod
    def tearDownClass(cls):
        cls.allocation_pool._revert_method('_get_default_locations')
        # cls.location_pool._revert_method('browse')
        super(TestStaffReallocationDefaultAllocatings, cls).tearDownClass()

    def test_calls_get_default_locations(self):
        """
        Test that it calls get_default_location
        """
        self.allocation_pool._get_default_allocatings(
            self.cr, self.uid, context='check_get_locations')
        self.assertTrue(location_called)

    def test_uses_location_ids_in_search(self):
        """
        Test that it uses location IDs when searching for users
        """
        self.allocation_pool._get_default_allocatings(self.cr, self.uid,
                                                      context='check_search')
        self.assertEqual(sent_location_id[0], self.bed)

    # def test_returns_users(self):
    #     """
    #     Test that it returns the users it finds
    #     """
    #     users = self.allocation_pool._get_default_users(self.cr, self.uid)
    #     self.assertEqual(users, self.USERS)
