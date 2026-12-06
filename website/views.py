"""
Authors: Luca Delucchi (Fondazione Edmund Mach), Claude (Anthropic)
"""

import os
import csv
import json
from datetime import date
from itertools import chain

from django.shortcuts import render
from django.conf import settings
from django.core.mail import send_mail
from django.db.models import Min, Q
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import HttpResponse, Http404
from core.models import Project, ResearchGroupProject
from euromammals.functions import is_datacurator
from events.models import Event
from events.models import EventExternal
from publications.models import Publication
from publications.models import PublicationExternal
from pagers.models import Pager
from euromammals.functions import deployment_distribution_plot
from euromammals.functions import metadata_per_group
from euromammals.functions import GPS_PROJECTS
from .forms import ContactForm


def homepage(request):
    """Function to return the home page"""
    today = date.today()
    myevents = Event.objects.filter(start__gt=today).filter(~Q(as_participant=True))[:6]
    reversed_events = sorted(myevents, key=lambda o: o.start)
    pubs = Publication.objects.all()[:6]
    return render(
        request,
        template_name="home.html",
        context={"events": reversed_events, "pubs": pubs},
    )


def contact_view(request):
    """Function for contact"""
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            # form.save()
            tolist = ["euromammals@fmach.it"]
            form_email = form.cleaned_data["from_email"]
            if form_email:
                tolist.append(form_email)
            for idstr in form.cleaned_data["project"]:
                try:
                    proj = Project.objects.get(id=int(idstr))
                    tolist.append(f"{proj.name.lower()}.datacurator@fmach.it")
                except Project.DoesNotExist:
                    pass
            email_subject = form.cleaned_data["subject"]
            email_message = f"FROM: {form.cleaned_data['contact_name']}\nEMAIL: {form_email}\nMESSAGE: {form.cleaned_data['message']}"
            email_sent = send_mail(
                email_subject, email_message, settings.EMAIL_HOST_USER, tolist
            )
            if email_sent:
                return render(request, "email_sent.html")
            else:
                return render(request, "500.html")
        else:
            errors = form.errors.keys()
            return render(request, "error.html", {"errs": errors})
    form = ContactForm()
    context = {"form": form}
    return render(request, "contact.html", context)


def logos(request):
    """Function to return the logos"""
    suffix_dir = os.path.join("img", "logos")
    logodir = os.path.join(settings.STATIC_ROOT, suffix_dir)
    print(logodir)
    mylogos = []
    for root, dirs, files in os.walk(logodir):
        for fil in files:
            mylogos.append(os.path.join(suffix_dir, fil))
    print(logos)
    context = {"logos": mylogos}
    return render(request, "logos.html", context)


def events(request):
    """Function to return the events"""
    myevents = Event.objects.filter(~Q(as_participant=True))
    projs = Project.objects.all()
    outputs = {}
    for proj in projs:
        outputs[str(proj)] = myevents.filter(projects=proj)
    return render(request, template_name="events.html", context={"items": outputs})


@login_required
def event(request, idd):
    """Function to return page for single event"""
    thisevent = Event.objects.get(id=idd)
    return render(request, template_name="event.html", context={"item": thisevent})


def metadata(request, project):
    proj = f"{project.lower()}_db"
    metadata = metadata_per_group(proj)
    if metadata is None:
        return render(
            request,
            template_name="metadata.html",
            context={"noitems": "No metadata available for this project."},
        )
    data = json.loads(metadata)

    return render(request, template_name="metadata.html", context={"items": data})


def publications(request):
    """Function to return the publications"""
    publis = (
        Publication.objects.all()
        .annotate(_project_order=Min("project__name"))
        .order_by("_project_order", "-year", "euro_id")
        .distinct()
    )
    external = PublicationExternal.objects.all().order_by("-year").distinct()
    return render(
        request,
        template_name="pubs.html",
        context={"pubs": publis, "exts": external},
    )


def educational(request):
    """Function to return the educational material"""
    return render(request, template_name="educational.html")


def project(request, projct):
    """Function to return project"""
    try:
        user_projs = request.user.projects.all()
    except Exception:
        user_projs = []
    jsonpath = os.path.join(settings.STATIC_ROOT, "projects", f"{projct.lower()}.json")
    jsonfile = open(jsonpath)
    data = json.load(jsonfile)
    proj = Project.objects.get(name=projct)
    if proj in user_projs:
        proj_template = proj.template_link
        proj_termofuse = proj.termsofuse_link
    else:
        proj_template = None
        proj_termofuse = None
    pubs = Publication.objects.filter(project=proj)
    extpub = PublicationExternal.objects.filter(project=proj)
    events = Event.objects.filter(projects=proj).filter(~Q(as_participant=True))
    participants = EventExternal.objects.filter(project=proj)
    if proj.name.lower() not in ("eurolynx"):
        try:
            plot_area = deployment_distribution_plot(dbname=f"{proj.name.lower()}_db")
        except Exception as e:
            print(f"Error occurred while generating plot for {proj.name}: {e}")
            plot_area = None
    else:
        plot_area = None
    if proj.name.lower():
        try:
            plot_research = deployment_distribution_plot(
                dbname=f"{proj.name.lower()}_db", research_group=True
            )
        except Exception as e:
            print(f"Error occurred while generating plot for {proj.name}: {e}")
            plot_research = None
    else:
        plot_research = None
    return render(
        request,
        template_name="project.html",
        context={
            "data": data,
            "proj": projct.lower(),
            "pubs": pubs,
            "events": events,
            "external_events": participants,
            "external_pubs": extpub,
            "template": proj_template,
            "termofuse": proj_termofuse,
            "plot_area": plot_area,
            "plot_research": plot_research,
        },
    )


@login_required
def pagers(request):
    """Function to return pagers

    Args:
        request (obj): the request object
    """
    user_projs = request.user.projects.all()
    extproj = Project.objects.filter(name="EXTERNAL")
    mamproj = Project.objects.filter(name="EUROMAMMALS")
    eurocam = Project.objects.filter(name="EUROCAM")
    all_projs = list(chain(user_projs, extproj, mamproj, eurocam))
    mypagers = Pager.objects.filter(project__in=all_projs).distinct()
    outputs = {}
    all = request.GET.get("all", None)
    if not all:
        mypagers = mypagers.filter(active=True)
    for proj in all_projs:
        outputs[str(proj)] = {
            "pagers": mypagers.filter(project=proj),
            "url": proj.pager_status,
        }
    return render(
        request,
        template_name="pagers.html",
        context={"items": outputs, "euromammalsurl": mamproj[0].pager_status},
    )


@login_required
def mailing(request):
    """Function to return mailing lists for a user

    Args:
        request (obj): the request object
    """
    user_projs = request.user.projects.all()
    outputs = {}
    for proj in user_projs:
        outputs[str(proj)] = proj.mailing_list
    return render(request, template_name="mailing.html", context={"items": outputs})


@login_required
def database(request):
    """Function to return database info

    Args:
        request (obj): the request object
    """
    return render(request, template_name="database.html")


@user_passes_test(is_datacurator)
def term_of_use(request):
    """Function to return a table with all the information about research groups with their term of use"""
    data = ResearchGroupProject.objects.all()
    format = request.GET.get("format", None)
    if format == "csv":
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="term_of_use.csv"'
        writer = csv.writer(response)
        writer.writerow(
            [
                "Research Group",
                "Project",
                "Year",
                "Contact People",
                "Contact User",
                "Term of Use",
            ]
        )
        for item in data:
            writer.writerow(
                [
                    item.researchgroup,
                    item.project,
                    item.year,
                    item.contact_people,
                    item.contact_user if item.contact_user else "",
                    item.term_of_use,
                ]
            )
        return response
    return render(request, template_name="term_of_use.html", context={"items": data})


@login_required
def movement(request, projct):
    """Function to return the animated map of a single animal movements"""
    user_projs = [p.name for p in request.user.projects.all()]
    names = {name.lower(): name for name in user_projs}
    if projct.lower() not in names or projct.lower() not in GPS_PROJECTS:
        raise Http404(f"Project {projct} not available")
    return render(
        request,
        template_name="movement.html",
        context={
            "proj": projct.lower(),
            "proj_name": names[projct.lower()],
            "animal": request.GET.get("animal", ""),
        },
    )
