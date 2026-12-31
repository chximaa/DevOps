package com.example.demo.dto;

import com.example.demo.entity.*;
import java.time.*;
import java.time.format.*;
import java.util.*;
import org.springframework.context.i18n.LocaleContextHolder;

public final class Views {
    private Views() {}

    private static String display(LocalDate date) {
        if (date == null) return null;
        Locale locale = LocaleContextHolder.getLocale();
        return date.format(DateTimeFormatter.ofLocalizedDate(FormatStyle.LONG).withLocale(locale));
    }

    private static List<Link> actions(String path, UUID id, Link relation) {
        String item = path + "/" + id;
        return List.of(Link.get("self", item), Link.get("collection", path), relation,
                new Link("update", item, "PATCH"), new Link("delete", item, "DELETE"));
    }

    public record UserView(UUID id, String title, String firstName, String lastName, String email,
            String organization, LocalDate dateOfBirth, Instant registerDate, String phone, String picture,
            Location location, String dateOfBirthDisplay, String registerDateDisplay, List<Link> links) {}

    public static UserView user(User u) {
        return new UserView(u.id, u.title, u.firstName, u.lastName, u.email, u.organization, u.dateOfBirth,
                u.registerDate, u.phone, u.picture, u.location, display(u.dateOfBirth),
                display(u.registerDate.atZone(ZoneOffset.UTC).toLocalDate()),
                actions("/v2/users", u.id, Link.get("models", "/v2/models?owner=" + u.id)));
    }

    public record ModelView(UUID id, String name, String description, String framework, String version,
            String artifactUrl, Instant publishDate, String publishDateDisplay, UserPreview owner, List<Link> links) {}

    public static ModelView model(MlModel m) {
        return new ModelView(m.id, m.name, m.description, m.framework, m.version, m.artifactUrl, m.publishDate,
                display(m.publishDate.atZone(ZoneOffset.UTC).toLocalDate()), UserPreview.of(m.owner),
                actions("/v2/models", m.id, Link.get("owner", "/v2/users/" + m.owner.id)));
    }

    public record Deleted(UUID id, List<Link> links) {}
}
