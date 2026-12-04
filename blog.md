---
layout: page
title: Blog
---
{% comment %}Hidden previews (front matter `draft: true`) are never listed. See CLAUDE.md "Hidden previews".{% endcomment %}
{% assign listed_posts = site.posts | where_exp: "post", "post.draft != true" %}

{% assign ml_posts = listed_posts | where: "section", "ml" %}
{% assign music_posts = listed_posts | where: "section", "music" %}
{% assign psychology_posts = listed_posts | where: "section", "psychology" %}
{% assign meta_posts = listed_posts | where: "section", "meta-research" %}
{% assign agentic_posts = listed_posts | where: "section", "agentic-coding" %}

## Machine Learning

*Energy-based models, autoregressive models, learning theory, and formal methods for AI.*

<ul class="post-list">{% for post in ml_posts %}{% assign post_yyyymmdd = post.date | date: "%Y%m%d" %}{% if post_yyyymmdd > "20260508" %}
  <li>
    <span class="post-meta">{{ post.date | date: "%b %-d, %Y" }}</span>
    <h3><a class="post-link" href="{{ post.url | relative_url }}">{{ post.title | escape }}</a></h3>
  </li>{% endif %}{% endfor %}
  <li>
    <span class="post-meta">May 8, 2026</span>
    <h3><a class="post-link" href="{{ site.baseurl }}veribench/blog/veribench-launch/">VeriBench: An End-to-End Formal Verification Benchmark for AI Coding Agents</a></h3>
  </li>{% for post in ml_posts %}{% assign post_yyyymmdd = post.date | date: "%Y%m%d" %}{% if post_yyyymmdd <= "20260508" %}
  <li>
    <span class="post-meta">{{ post.date | date: "%b %-d, %Y" }}</span>
    <h3><a class="post-link" href="{{ post.url | relative_url }}">{{ post.title | escape }}</a></h3>
  </li>{% endif %}{% endfor %}
</ul>

## Music

*Jazz, arrangements, and other musical projects.*

<ul class="post-list">{% for post in music_posts %}
  <li>
    <span class="post-meta">{{ post.date | date: "%b %-d, %Y" }}</span>
    <h3><a class="post-link" href="{{ post.url | relative_url }}">{{ post.title | escape }}</a></h3>
  </li>{% endfor %}
</ul>

## Psychology

*Therapy, anxiety, mindfulness, habits, and behavior change.*

<ul class="post-list">{% for post in psychology_posts %}
  <li>
    <span class="post-meta">{{ post.date | date: "%b %-d, %Y" }}</span>
    <h3><a class="post-link" href="{{ post.url | relative_url }}">{{ post.title | escape }}</a></h3>
  </li>{% endfor %}
</ul>

## Meta-Research: How to Do Research

*Picking directions, moving fast for good reason, writing clearly, and thriving in the research community.*

<ul class="post-list">{% for post in meta_posts %}
  <li>
    <span class="post-meta">{{ post.date | date: "%b %-d, %Y" }}</span>
    <h3><a class="post-link" href="{{ post.url | relative_url }}">{{ post.title | escape }}</a></h3>
  </li>{% endfor %}
</ul>

## Agentic Coding

*Working with AI coding agents: workflows, prompt design, and writing in the AI era.*

<ul class="post-list">{% for post in agentic_posts %}
  <li>
    <span class="post-meta">{{ post.date | date: "%b %-d, %Y" }}</span>
    <h3><a class="post-link" href="{{ post.url | relative_url }}">{{ post.title | escape }}</a></h3>
  </li>{% endfor %}
</ul>

{% assign known_sections = "ml|music|psychology|meta-research|agentic-coding" | split: "|" %}
{% assign other_count = 0 %}
{% for post in listed_posts %}{% unless known_sections contains post.section %}{% assign other_count = other_count | plus: 1 %}{% endunless %}{% endfor %}
{% if other_count > 0 %}
## Other

<ul class="post-list">{% for post in listed_posts %}{% unless known_sections contains post.section %}
  <li>
    <span class="post-meta">{{ post.date | date: "%b %-d, %Y" }}</span>
    <h3><a class="post-link" href="{{ post.url | relative_url }}">{{ post.title | escape }}</a></h3>
  </li>{% endunless %}{% endfor %}
</ul>
{% endif %}
