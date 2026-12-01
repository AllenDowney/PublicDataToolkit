def pytest_addoption(parser):
    parser.addoption("--update-snapshots", action="store_true", default=False,
                     help="write the site snapshots from the current generator (test_site_snapshots.py)")
