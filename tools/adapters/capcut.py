"""Plan production routes using verified capabilities; no cloud mutation."""

ROUTES = {'hyperframes-first', 'capcut-first', 'hybrid'}


def plan(route, *, capcut_timeline_verified=False, capcut_upload_verified=False):
    """Return an honest handoff plan; capability flags require live evidence."""
    if route not in ROUTES:
        raise ValueError('Unknown production route')
    if route == 'hyperframes-first':
        return {'route': route, 'authority': 'hyperframes', 'status': 'available',
                'capcut_handoff': 'verified' if capcut_upload_verified else 'manual'}
    ready = capcut_timeline_verified and (route != 'hybrid' or capcut_upload_verified)
    return {'route': route, 'authority': 'capcut' if ready else None,
            'status': 'available' if ready else 'blocked-unverified',
            'capcut_handoff': 'verified' if capcut_upload_verified else 'manual'}


def asset_allowed(*, free_verified, licensed_platforms, platforms):
    """Deny unverified pricing or rights for any requested destination."""
    return bool(free_verified and licensed_platforms and platforms and
                all(platform in licensed_platforms for platform in platforms))
