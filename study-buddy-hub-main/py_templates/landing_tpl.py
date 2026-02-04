from flask import render_template


def render(context=None, **kwargs):
    ctx = {} if context is None else dict(context)
    ctx.update(kwargs)
    return render_template('landing.html', **ctx)
