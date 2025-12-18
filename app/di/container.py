class DIContainer:
    def __init__(self):
        self._services = {}
        self._singleton_instances = {}
        self._registered_singleton_types = {}

    def register_singleton(self, interface, implementation_factory):
        temp_instance = implementation_factory()
        impl_type = type(temp_instance)
        
        if impl_type in self._registered_singleton_types:
            original_interface = self._registered_singleton_types[impl_type]
            original_factory, _ = self._services[original_interface]
            self._services[interface] = (original_factory, True)
        else:
            self._services[interface] = (implementation_factory, True)
            self._registered_singleton_types[impl_type] = interface

    def register_transient(self, interface, implementation_factory):
        self._services[interface] = (implementation_factory, False)

    def resolve(self, interface):
        if interface in self._singleton_instances:
            return self._singleton_instances[interface]

        factory, is_singleton = self._services[interface]
        instance = factory()

        if is_singleton:
            self._singleton_instances[interface] = instance

        return instance