package com.example.demo.service;

import com.example.demo.dto.Browse;
import com.example.demo.dto.UserCreate;
import com.example.demo.repository.ModelRepository;
import com.example.demo.exception.OwnerInUseException;
import com.example.demo.dto.UserUpdate;
import com.example.demo.entity.User;
import com.example.demo.exception.DuplicateEmailException;
import com.example.demo.exception.NotFoundException;
import com.example.demo.repository.UserRepository;
import java.util.UUID;
import org.springframework.data.domain.Page;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
@Transactional(readOnly = true)
public class UserService {
    private final UserRepository repo;

    private final ModelRepository models;

    public UserService(UserRepository repo, ModelRepository models) {
        this.repo = repo;
        this.models = models;
    }

    public User find(UUID id) {
        return repo.findById(id).orElseThrow(NotFoundException::new);
    }

    public Page<User> list(Browse options, String organization, String title) {
        var spec = options.<User>search("firstName", "lastName", "organization");
        if (organization != null) spec = spec.and((root, query, cb) -> cb.equal(root.get("organization"), organization));
        if (title != null) spec = spec.and((root, query, cb) -> cb.equal(root.get("title"), title));
        return repo.findAll(spec, options.pageable("registerDate", "firstName", "lastName", "organization"));
    }

    @Transactional
    public User create(UserCreate request) {
        if (repo.existsByEmail(request.email()))
            throw new DuplicateEmailException();
        var user = new User();
        user.title = request.title() == null ? "" : request.title();
        user.firstName = request.firstName();
        user.lastName = request.lastName();
        user.email = request.email();
        user.organization = request.organization();
        user.dateOfBirth = request.dateOfBirth();
        user.phone = request.phone();
        user.picture = request.picture();
        user.location = request.location();
        return repo.save(user);
    }

    @Transactional
    public User update(UUID id, UserUpdate request) {
        var user = find(id);
        if (request.title() != null) user.title = request.title();
        if (request.firstName() != null) user.firstName = request.firstName();
        if (request.lastName() != null) user.lastName = request.lastName();
        if (request.organization() != null) user.organization = request.organization();
        if (request.dateOfBirth() != null) user.dateOfBirth = request.dateOfBirth();
        if (request.phone() != null) user.phone = request.phone();
        if (request.picture() != null) user.picture = request.picture();
        if (request.location() != null) user.location = request.location();
        return repo.save(user);
    }

    @Transactional
    public UUID delete(UUID id) {
        if (models.existsByOwnerId(id)) throw new OwnerInUseException();
        repo.delete(find(id));
        return id;
    }
}
