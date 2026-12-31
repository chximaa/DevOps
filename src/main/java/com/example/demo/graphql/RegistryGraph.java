package com.example.demo.graphql;

import com.example.demo.dto.*;
import com.example.demo.entity.*;
import com.example.demo.service.*;
import jakarta.validation.Valid;
import java.util.UUID;
import org.springframework.data.domain.Page;
import org.springframework.graphql.data.method.annotation.*;
import org.springframework.stereotype.Controller;
import org.springframework.transaction.event.TransactionalEventListener;
import reactor.core.publisher.*;

@Controller
public class RegistryGraph {
    private final ModelService models;
    private final UserService users;
    private final Sinks.Many<MlModel> created = Sinks.many().multicast().directBestEffort();

    public RegistryGraph(ModelService models, UserService users) {
        this.models = models;
        this.users = users;
    }

    private static Browse browse(Browse options) {
        return options == null ? new Browse(null, null, null, null, null, null) : options;
    }

    @QueryMapping
    User user(@Argument UUID id) { return users.find(id); }

    @QueryMapping
    MlModel model(@Argument UUID id) { return models.find(id); }

    @QueryMapping
    Page<User> users(@Argument Browse options, @Argument String organization, @Argument String title) {
        return users.list(browse(options), organization, title);
    }

    @QueryMapping
    Page<MlModel> models(@Argument Browse options, @Argument String framework, @Argument UUID owner) {
        return models.list(browse(options), framework, owner);
    }

    @SchemaMapping(typeName = "User", field = "models")
    Page<MlModel> owned(User user, @Argument Browse options, @Argument String framework) {
        return models.list(browse(options), framework, user.id);
    }

    @MutationMapping
    User createUser(@Argument @Valid UserCreate input) { return users.create(input); }

    @MutationMapping
    User updateUser(@Argument UUID id, @Argument @Valid UserUpdate input) { return users.update(id, input); }

    @MutationMapping
    UUID deleteUser(@Argument UUID id) { return users.delete(id); }

    @MutationMapping
    MlModel createModel(@Argument @Valid ModelInput input) { return models.create(input); }

    @MutationMapping
    MlModel updateModel(@Argument UUID id, @Argument @Valid ModelUpdate input) { return models.update(id, input); }

    @MutationMapping
    UUID deleteModel(@Argument UUID id) { return models.delete(id); }

    @TransactionalEventListener
    void onCreated(MlModel model) { created.tryEmitNext(model); }

    @SubscriptionMapping
    Flux<MlModel> modelCreated() { return created.asFlux(); }
}
