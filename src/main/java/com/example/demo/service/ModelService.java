package com.example.demo.service;

import com.example.demo.dto.*;
import com.example.demo.entity.MlModel;
import com.example.demo.exception.NotFoundException;
import com.example.demo.repository.ModelRepository;
import java.util.UUID;
import org.springframework.context.ApplicationEventPublisher;
import org.springframework.data.domain.Page;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
@Transactional(readOnly = true)
public class ModelService {
    private final ModelRepository models;
    private final UserService users;

    private final ApplicationEventPublisher events;

    public ModelService(ModelRepository models, UserService users, ApplicationEventPublisher events) {
        this.events = events;
        this.models = models;
        this.users = users;
    }

    public MlModel find(UUID id) {
        return models.findById(id).orElseThrow(NotFoundException::new);
    }

    public Page<MlModel> list(Browse options, String framework, UUID owner) {
        var spec = options.<MlModel>search("name", "description");
        if (framework != null) spec = spec.and((root, query, cb) -> cb.equal(root.get("framework"), framework));
        if (owner != null) spec = spec.and((root, query, cb) -> cb.equal(root.get("owner").get("id"), owner));
        return models.findAll(spec, options.pageable("publishDate", "name", "framework", "version"));
    }

    @Transactional
    public MlModel create(ModelInput input) {
        var model = new MlModel();
        model.owner = users.find(input.owner());
        model.name = input.name();
        model.description = input.description();
        model.framework = input.framework();
        model.version = input.version();
        model.artifactUrl = input.artifactUrl();
        models.save(model);
        events.publishEvent(model);
        return model;
    }

    @Transactional
    public MlModel update(UUID id, ModelUpdate input) {
        var model = find(id);
        if (input.name() != null) model.name = input.name();
        if (input.description() != null) model.description = input.description();
        if (input.framework() != null) model.framework = input.framework();
        if (input.version() != null) model.version = input.version();
        if (input.artifactUrl() != null) model.artifactUrl = input.artifactUrl();
        return model;
    }

    @Transactional
    public UUID delete(UUID id) {
        models.delete(find(id));
        return id;
    }
}
