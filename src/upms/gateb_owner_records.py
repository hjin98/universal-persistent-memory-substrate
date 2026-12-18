"""Independently read and translate the R13 public owner records."""

from dataclasses import dataclass
import json
from pathlib import Path
import re

from . import gateb_host as host
from . import gateb_lock as locks
from . import gateb_protocol as model
from .gateb_ledger import IDENTIFIER, require


def _role(name):
    return "scratch:" + name


def _request(row):
    return model.Request(row.request_id, row.enrollment, int(row.attempt), _role(row.name),
                         row.generation, row.filesystem_uuid, row.ledger_digest)


@dataclass(frozen=True)
class ScratchObservation:
    role: str
    mapping: int | None
    directory: model.Directory | None
    request_row: bytes | None = None
    capture_staging: tuple[int, ...] = ()


@dataclass(frozen=True)
class OwnerRecords:
    instance: str
    ledger_path: str
    manifest: host.Manifest

    def serials(self, acquisition):
        # The shared lifecycle acquisition excludes owner publication even
        # after the configuration and manifest publication bracket closes.
        try:
            return parse_serials(locks.read_owner_file(acquisition, acquisition.root / "etc/upms-luks.d/serials.tsv"))
        except FileNotFoundError as error:
            raise model.Refused("owner_serial_document_missing") from error

    def policy_scope(self):
        """Only the public current and open-intent bodies define the affected set."""
        current = {row.name: row.protection.generation for row in self.manifest.current}
        openings = {row.name: row for row in self.manifest.openings}
        slots = []
        for name in locks.ROLES[1:]:
            opening = openings.get(name)
            slots.append(model.Scratch(
                _role(name), (), current.get(name), None, None,
                opening=None if opening is None else (opening.generation, opening.boot_id),
                open_intent=opening is not None and opening.intent,
            ))
        return tuple(slots)

    def scratches(self, observations, serials, boot):
        manifest = self.manifest
        require(tuple(item.role for item in observations) == model.PROFILE_SCRATCH,
                "scratch_role_set_missing_or_mismatched")
        slots = []
        for item, serial in zip(observations, serials, strict=True):
            name = item.role.removeprefix("scratch:")
            retired = [model.Generation(row.generation, row.reason, row.request_id or "",
                                        row.tainted, row.filesystem_uuid)
                       for row in manifest.retired if row.name == name]
            current = next((row for row in manifest.current if row.name == name), None)
            opening = next((row for row in manifest.openings if row.name == name), None)
            number = current.protection.generation if current is not None else None
            intents = tuple((row.generation, row.request_id) for row in manifest.intents if row.name == name)
            if current is not None:
                retired.append(model.Generation(number, close_request=dict(intents).get(number, ""),
                                                tainted=current.tainted, filesystem=current.filesystem_uuid))
            if opening is not None:
                retired.append(model.Generation(opening.generation, tainted=opening.tainted,
                                                filesystem=opening.filesystem_uuid))
            generations = tuple(sorted(retired, key=lambda row: row.number))
            require(len(generations) + 1 == serial, "generation_history_missing")
            if item.mapping is not None:
                generation = next((row for row in generations if row.number == item.mapping), None)
                require(generation is not None and generation.retired_by == ""
                        and (item.directory is None or item.directory.role == item.role
                             and item.directory.filesystem == generation.filesystem
                             and item.directory.protection == "plain-ephemeral"),
                        "scratch_mapping_identity_unproved")
                require(manifest.boot_state[0] == boot
                        and (opening is None or opening.boot_id == boot),
                        "earlier_boot_mapping_present_or_ambiguous")
            else:
                require(item.directory is None, "scratch_mapping_identity_unproved")
            request = None
            if item.request_row is not None:
                request = _request(host.parse_retirement_request(item.request_row, boot))
                require(request.role == item.role, "retirement_request_binding_mismatch")
            if intents:
                require(request is not None and all(_request(row) == request for row in manifest.intents
                                                   if row.name == name),
                        "retirement_request_binding_mismatch")
            slots.append(model.Scratch(
                item.role, generations, number, item.mapping, item.directory, serial,
                None if opening is None else (opening.generation, opening.boot_id),
                open_intent=opening is not None and opening.intent,
                interrupted_open=opening is not None and opening.intent,
                request=request,
                completions=tuple(model.Completion(_request(row), row.boot_id)
                                  for row in manifest.completions if row.name == name),
                close_intents=intents, capture_staging=item.capture_staging,
            ))
        return tuple(slots)

    def policy(self, chain, *, witness_only=False):
        manifest = self.manifest
        rows = {entry.digest: entry for entry in chain.records}
        for digest, identity, origin in manifest.policy_receipts:
            row = rows.get(digest)
            if row is None and witness_only:
                continue  # A missing row does not erase the independently surviving receipt.
            require(row is not None, "projected_policy_witness_missing")
            require(row.data[0] == identity
                    and origin == ("owner_tool" if len(row.data) == 3 else "supervisor"),
                    "policy_receipt_binding_mismatch")
            if manifest.incident is not None and manifest.incident.identity == identity:
                require(row.data[1] == tuple((_role(name), number)
                                            for name, number in manifest.incident.affected),
                        "policy_receipt_binding_mismatch")
        incident = manifest.incident
        return dict(
            policy_guard=manifest.policy_guard[0],
            policy_uncertain=() if incident is None else tuple((_role(name), number)
                                                               for name, number in incident.affected),
            policy_incident="" if incident is None else incident.identity,
            policy_projected=tuple(digest for digest, _, _ in manifest.policy_receipts),
        )

    def dispositions(self):
        return tuple((int(attempt), _role(role), int(number), taint == "yes",
                      "" if request == "-" else request, removal, "" if incident == "-" else incident, proof)
                     for _, attempt, role, number, _, taint, request, removal, incident, proof
                     in self.manifest.dispositions)

    def replacement(self):
        row = self.manifest.replacement
        if row is None:
            return None
        _, release, scope, proof = row
        return (release, tuple(model.Directory(**item) for item in json.loads(scope))), proof


def parse_serials(raw):
    lines = host._lines(raw, "serials")
    require(lines[0] == "format\t8" and len(lines) == 5, "invalid_owner_serial_document")
    serials = []
    for name, line in zip(locks.ROLES[1:], lines[1:-1], strict=True):
        fields = line.split("\t")
        require(len(fields) == 3 and fields[:2] == ["generation_serial", name]
                and re.fullmatch(r"[1-9][0-9]{0,18}", fields[2]), "invalid_owner_serial_document")
        serials.append(int(fields[2]))
    fields = lines[-1].split("\t")
    require(len(fields) == 2 and fields[0] == "restore_serial"
            and re.fullmatch(r"0|[1-9][0-9]{0,18}", fields[1]), "invalid_owner_serial_document")
    return tuple(serials), int(fields[1])


def read_owner_records(acquisition):
    root = acquisition.root
    public = root / "etc/upms-luks.d"
    locks.check_owner_publication(acquisition, public)
    try:
        config = locks.read_owner_file(acquisition, public / "instance.tsv")
        lines = host._lines(config, "instance")
        require(len(lines) == 1, "invalid_owner_instance_configuration")
        fields = lines[0].split("\t")
        require(len(fields) == 2 and IDENTIFIER.fullmatch(fields[0]), "invalid_owner_instance_configuration")
        instance, ledger = fields
        locator = Path(host._absolute_path(ledger))
        require(locator != Path("/") and not locator.is_relative_to("/mnt/upms"),
                "invalid_external_ledger_locator")
        manifest = host.parse_manifest(locks.read_owner_file(acquisition, public / "manifest.tsv"))
        require(manifest.revision == 8, "owner_revision_8_required")
    except FileNotFoundError as error:
        raise model.Refused("owner_records_missing") from error
    locks.check_owner_publication(acquisition, public)
    if manifest.enrollment is not None:
        require(manifest.enrollment[0] == instance and manifest.enrollment[2] == ledger,
                "enrollment_binding_mismatch")
    return OwnerRecords(instance, ledger, manifest)


def read_current_boot(acquisition):
    try:
        return host._uuid(host._single_line(acquisition.root / "proc/sys/kernel/random/boot_id"))
    except FileNotFoundError as error:
        raise model.Refused("owner_records_missing") from error
