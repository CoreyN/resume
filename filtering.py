"""Profile-based filtering for resume data."""

import copy


def resolve_profile(data, profile_name):
    """Look up a profile by name from the data's profiles section.

    Returns a synthetic include-all profile if no profile_name is given.
    """
    if not profile_name:
        return {"include_all": True}

    profiles = data.get("profiles", {})
    if profile_name not in profiles:
        available = ", ".join(profiles.keys()) if profiles else "none"
        raise ValueError(
            f"Unknown profile '{profile_name}'. Available profiles: {available}"
        )

    return profiles[profile_name]


def filter_data(data, profile):
    """Deep-copy data, filter by profile tags, resolve variants, and strip metadata keys."""
    filtered = copy.deepcopy(data)

    # Remove the profiles section from output
    filtered.pop("profiles", None)

    if profile.get("include_all"):
        _strip_metadata(filtered)
        return filtered

    profile_tags = set(profile.get("tags", []))
    variant_name = profile.get("variant")

    # Filter skill categories
    if "skill_categories" in filtered:
        filtered["skill_categories"] = [
            cat for cat in filtered["skill_categories"]
            if _item_matches(cat, profile_tags)
        ]

    # Filter experiences and their bullets
    if "experiences" in filtered:
        kept_experiences = []
        for exp in filtered["experiences"]:
            if not _item_matches(exp, profile_tags):
                continue

            if "bullets" in exp:
                kept_bullets = []
                for b in exp["bullets"]:
                    if not _item_matches(b, profile_tags):
                        continue
                    b = _resolve_bullet_text(b, variant_name)
                    if "sub_bullets" in b:
                        b["sub_bullets"] = [
                            _resolve_bullet_text(sb, variant_name)
                            for sb in b["sub_bullets"]
                            if _item_matches(sb, profile_tags)
                        ]
                        if not b["sub_bullets"]:
                            continue
                    kept_bullets.append(b)
                exp["bullets"] = kept_bullets
                # Drop experiences whose bullets were all filtered out
                if not exp["bullets"]:
                    continue

            kept_experiences.append(exp)

        filtered["experiences"] = kept_experiences

    _strip_metadata(filtered)
    return filtered


def _item_matches(item, profile_tags):
    """Return True if an item should be included for the given profile tags.

    Items with no tags are always included. Items with tags are included
    only if at least one tag intersects the profile's tags.
    """
    item_tags = item.get("tags")
    if not item_tags:
        return True
    return bool(set(item_tags) & profile_tags)


def _resolve_bullet_text(bullet, variant_name):
    """Resolve variant text for a bullet, falling back to the default text."""
    if variant_name and "variants" in bullet:
        variant_text = bullet["variants"].get(variant_name)
        if variant_text:
            bullet["text"] = variant_text
    return bullet


def _strip_metadata(data):
    """Remove tags and variants keys from all items in the data."""
    for cat in data.get("skill_categories", []):
        cat.pop("tags", None)

    for exp in data.get("experiences", []):
        exp.pop("tags", None)
        for bullet in exp.get("bullets", []):
            bullet.pop("tags", None)
            bullet.pop("variants", None)
            for sub in bullet.get("sub_bullets", []):
                sub.pop("tags", None)
                sub.pop("variants", None)
