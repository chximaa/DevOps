package com.example.demo.dto;

import com.example.demo.exception.InvalidQueryException;
import jakarta.persistence.criteria.Predicate;
import java.util.*;
import org.springframework.data.domain.*;
import org.springframework.data.jpa.domain.Specification;

public record Browse(Integer page, Integer limit, Integer offset, String sort, String direction, String q) {
    public Browse {
        limit = limit == null ? 10 : limit;
        if (limit < 1 || limit > 100 || (page != null && offset != null)
                || (offset != null && offset < 0) || (page != null && page < 1))
            throw new InvalidQueryException();
        if (offset == null) {
            page = page == null ? 1 : page;
            long start = (page - 1L) * limit;
            if (start > Integer.MAX_VALUE) throw new InvalidQueryException();
            offset = (int) start;
        }
        if (offset > Integer.MAX_VALUE - limit) throw new InvalidQueryException();
        page = offset / limit + 1;
        direction = direction == null ? "asc" : direction;
        if (!Set.of("asc", "desc").contains(direction)) throw new InvalidQueryException();
    }

    public Pageable pageable(String defaultField, String... fields) {
        String field = sort == null ? defaultField : sort;
        if (!field.equals(defaultField) && !Arrays.asList(fields).contains(field))
            throw new InvalidQueryException();
        Sort order = Sort.by(Sort.Direction.fromString(direction), field).and(Sort.by("id"));
        // An offset need not be aligned to a page boundary.
        return new PageRequest(page - 1, limit, order) {
            @Override public long getOffset() { return offset; }
        };
    }

    public <T> Specification<T> search(String... fields) {
        return (root, query, cb) -> {
            if (q == null || q.isBlank()) return cb.conjunction();
            String term = q.strip().toLowerCase(Locale.ROOT);
            return cb.or(Arrays.stream(fields)
                    .map(field -> cb.gt(cb.locate(cb.lower(root.get(field)), term), 0))
                    .toArray(Predicate[]::new));
        };
    }
}
