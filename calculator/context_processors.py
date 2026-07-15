def user_roles(request):
    if request.user.is_authenticated:
        try:
            roles = request.user.profile.roles if request.user.profile.roles else []
        except:
            roles = []
    else:
        roles = []
    return {'user_roles': roles}